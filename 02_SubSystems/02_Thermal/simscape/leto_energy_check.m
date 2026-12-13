function [worst, perNode] = leto_energy_check(caseFile, out, actualPump_W)
%LETO_ENERGY_CHECK Independent nodal energy balance from the logged temperatures.
%
%   [worst, perNode] = LETO_ENERGY_CHECK(caseFile, out, actualPump_W)
%
%   Recomputes each node's steady energy balance from the case file and the
%   final logged temperatures, and returns the worst absolute residual in W.
%
%   Why this and not a solver residual: Simscape uses a conserving-port
%   formulation, so heat flows balance at every node by construction. A number
%   read out of the solver would report its convergence tolerance, not whether
%   the physics closes. This check is independent of Simscape's internals — it
%   uses only the case definition and the temperatures — so it genuinely tests
%   that the model solved the balance it was given, and it reproduces the
%   per-node criterion used for the two-node benchmark.
%
%   Steady cases only. A transient case is not in balance at an arbitrary time.

SIGMA = 5.670374419e-08;
c = jsondecode(fileread(caseFile));
if isfield(c, 'transient')
    error('LETO:TransientBalance','The steady balance check requires a steady case.');
end

nodes = leto_as_cell(c.nodes);
T = containers.Map();
for i = 1:numel(nodes)
    if isfield(nodes{i}, 'T_fixed_K')
        T(nodes{i}.id) = nodes{i}.T_fixed_K;
    else
        ts = leto_signal(out, ['T_' matlab.lang.makeValidName(nodes{i}.id)]);
        if isa(ts, 'timeseries'), T(nodes{i}.id) = ts.Data(end); else, T(nodes{i}.id) = ts(end); end
    end
end

R = containers.Map();
for i = 1:numel(nodes)
    n = nodes{i};
    if isfield(n, 'T_fixed_K'), continue, end
    r = leto_field(n, 'Q_W', 0) + leto_absorbed(n);
    surfs = {}; if isfield(n, 'surfaces'), surfs = leto_as_cell(n.surfaces); end
    for k = 1:numel(surfs)
        s = surfs{k};
        r = r - s.eps_IR * SIGMA * s.area_m2 * (T(n.id)^4 - leto_field(s, 'T_sink_K', 0)^4);
    end
    R(n.id) = r;
end

links = leto_as_cell(c.conductive_links);
for i = 1:numel(links)
    l = links{i};
    q = l.G_W_per_K * (T(l.a) - T(l.b));
    if isKey(R, l.a), R(l.a) = R(l.a) - q; end
    if isKey(R, l.b), R(l.b) = R(l.b) + q; end
end

if isfield(c, 'coolers')
    coolers = leto_as_cell(c.coolers);
    for i = 1:numel(coolers)
        cl = coolers{i};
        qp = actualPump_W(i);
        pe = qp / cl.COP;
        if isKey(R, cl.cold_node), R(cl.cold_node) = R(cl.cold_node) - qp; end
        if isKey(R, cl.hot_node),  R(cl.hot_node)  = R(cl.hot_node) + qp + pe; end
    end
end

heaters = leto_as_cell(leto_field(c,'heaters',[]));
for i = 1:numel(heaters)
    id = heaters{i}.node;
    signal = sprintf('P_htr%d_%s',i,matlab.lang.makeValidName(id));
    power = leto_signal(out,signal);
    if isKey(R,id), R(id) = R(id) + power.Data(end); end
end

perNode = R;
ids = keys(R);
worst = 0;
for i = 1:numel(ids)
    worst = max(worst, abs(R(ids{i})));
end
end
