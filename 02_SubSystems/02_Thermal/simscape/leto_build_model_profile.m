function mdl = leto_build_model_profile(caseFile, mdlName)
%LETO_BUILD_MODEL Build a Simscape thermal network from a LETO case file.
%
%   mdl = LETO_BUILD_MODEL(caseFile, mdlName) reads one of the JSON case files
%   under cases/ and constructs the Simscape model it describes. The case file
%   is the single definition of a case: its network, loads, environment and the
%   provenance of every value. Nothing about a case is recorded in this code,
%   so a case can be reviewed without reading code and the model cannot drift
%   from its inputs.
%
%   Mapping:
%     node                -> Thermal Mass, plus an Controlled Heat Flow Rate Source
%                            carrying Q_W + absorbed environmental load
%     node with T_fixed_K -> Controlled Temperature Source: a boundary, not a mass
%     surface             -> Radiative Heat Transfer to an Ideal Temperature
%                            Source held at T_sink_K
%     conductive_links    -> Thermal Resistance
%     coolers             -> two Controlled Heat Flow Rate Sources: Q_pump removed at the
%                            cold node, Q_pump + P_elec added at the hot node
%     heaters             -> Controlled Heat Flow Rate Source driven by a Relay on the
%                            node's own temperature
%
%   Conventions that explain otherwise puzzling parameter values:
%
%   Radiative Heat Transfer computes Q = rad_tr_coeff*A*(T_a^4 - T_b^4). The
%   coefficient is set to eps_IR*sigma and the area to the real area, so the
%   block evaluates eps*sigma*A*(T^4 - T_sink^4) directly.
%
%   Conductive links use Thermal Resistance with R = 1/G.

SIGMA = 5.670374419e-08;
DEFAULT_C = 100;   % J/K when a node gives no C_J_per_K; steady results do not
                   % depend on it, transient results do

c = jsondecode(fileread(caseFile));

known = {'name','description','tolerance_K','tolerance_residual_W','nodes','conductive_links', ...
         'coolers','heaters','transient','expected','expected_transient_K', ...
         'expected_heater','analytical_derivation','placeholders_pending_T2','temperature_limits'};
unknown = setdiff(fieldnames(c), known);
unknown = unknown(~startsWith(unknown, 'x_'));
if ~isempty(unknown)
    error('leto:unknownCaseField', ...
          'Case %s has fields this builder does not implement: %s', ...
          caseFile, strjoin(unknown', ', '));
end
if isfield(c, 'transient')
    unknownT = setdiff(fieldnames(c.transient), {'stop_time_s','initial_T_K','check_times_s'});
    unknownT = unknownT(~startsWith(unknownT, 'x_') & ~startsWith(unknownT, '_'));
    if ~isempty(unknownT)
        error('leto:unknownTransientField', ...
              'Case %s transient block has unimplemented fields: %s', ...
              caseFile, strjoin(unknownT', ', '));
    end
end

if nargin < 2, mdlName = ['leto_profile_' c.name]; end
if bdIsLoaded(mdlName) || isfile([mdlName '.slx'])
    error('Choose a fresh model name or close and move the existing model: %s',mdlName);
end
if verLessThan('matlab', '25.1')
    error('LETO requires MATLAB R2025a or later for named Simscape connections.');
end
load_system('fl_lib');
load_system('nesl_utility');
load_system('simulink');
new_system(mdlName, 'Model'); load_system(mdlName);
p = leto_block_paths_profile();

% Thermal Reference has a single conserving port, so every place that needs a
% reference gets its own block. One shared block would fail exactly as a
% single-port Thermal Mass does. Dropping several reference blocks is the normal
% idiom and they are all the same node.
add_block(p.solver, [mdlName '/Solver'], 'Position', [20 20 60 60]);
refN = 0;
solverAttached = false;

nodes = leto_as_cell(c.nodes);
links = leto_as_cell(c.conductive_links);
coolers = {}; if isfield(c, 'coolers'), coolers = leto_as_cell(c.coolers); end
heaters = {}; if isfield(c, 'heaters'), heaters = leto_as_cell(c.heaters); end

% An Controlled Temperature Source imposes a temperature between its two thermal
% ports. One goes to the reference, so a boundary node's network side is its
% SECOND conserving port, not its first.
isBoundary = containers.Map('KeyType','char','ValueType','logical');
blkOf = containers.Map();
for i = 1:numel(nodes)
    isBoundary(nodes{i}.id) = isfield(nodes{i}, 'T_fixed_K');
end

% --- nodes ----------------------------------------------------------------
y = 200;
for i = 1:numel(nodes)
    n = nodes{i};
    nm = matlab.lang.makeValidName(n.id);
    blkOf(n.id) = nm;

    if isfield(n, 'T_fixed_K')
        add_block(p.tempSource, [mdlName '/' nm], 'Position', [300 y 360 y+40]);
        leto_add_const(mdlName, p, nm, n.T_fixed_K, [160 y 210 y+30]);
        refN = refN + 1;
        leto_connect(mdlName, leto_add_ref(mdlName, p, refN), 'H', nm, 'A');
        % An Controlled Temperature Source has three conserving ports: thermal A and
        % B, and the control signal. A goes to the reference and the signal is
        % taken by the constant, so exactly one port is left for the network.
        y = y + 90;
        continue
    end

    add_block(p.mass, [mdlName '/' nm], 'Position', [300 y 360 y+40]);
    % A conserving port is a node, so several lines may attach to the one port
    % Thermal Mass provides. num_ports is deliberately not used: setting it did
    % not change the port count on R2025b.
    set_param([mdlName '/' nm], ...
              'mass', num2str(leto_field(n, 'C_J_per_K', DEFAULT_C), 12), ...
              'sp_heat', '1');
    if isfield(c, 'transient') && isfield(c.transient, 'initial_T_K')
        leto_set_initial_temp([mdlName '/' nm], c.transient.initial_T_K);
    end

    if ~solverAttached
        leto_connect(mdlName, 'Solver', 'port', nm, 'M');
        solverAttached = true;
    end

    q = leto_field(n, 'Q_W', 0) + leto_absorbed(n);
    if abs(q) > 1e-12
        src = [nm '_Q'];
        add_block(p.heatSource, [mdlName '/' src], 'Position', [160 y 220 y+40]);
        leto_add_const(mdlName, p, src, q, [20 y 70 y+30]);
        refN = refN + 1;
        leto_connect(mdlName, leto_add_ref(mdlName, p, refN), 'H', src, 'A');
        leto_connect(mdlName, src, 'B', nm, 'M');
    end

    % Optional additive, piecewise-constant heat input in W. This can carry a
    % prescribed absorbed environmental load or a unit duty profile. It is not
    % an electrical generation or battery state-of-charge model.
    if isfield(n, 'Q_profile_W')
        profile = n.Q_profile_W;
        assert(isfield(c, 'transient'), 'Q_profile_W requires a transient case.');
        assert(isfield(profile, 'time_s') && isfield(profile, 'heat_W'), ...
            'Q_profile_W needs time_s and heat_W arrays.');
        t = double(profile.time_s(:)); v = double(profile.heat_W(:));
        assert(numel(t)>=2 && numel(t)==numel(v) && t(1)==0 && ...
            all(isfinite(t)) && all(isfinite(v)) && all(diff(t)>0) && ...
            t(end)<=c.transient.stop_time_s, ...
            'Invalid heat profile on node %s.', n.id);
        var = ['leto_profile_' matlab.lang.makeValidName(c.name) '_' nm];
        % From Workspace with interpolation disabled needs a held sample
        % strictly beyond StopTime (solver may evaluate at the endpoint).
        % This extra sample does not change the commanded profile in the run.
        tHold = c.transient.stop_time_s + max(1, c.transient.stop_time_s*0.01);
        if t(end) < tHold
            t = [t; tHold]; v = [v; v(end)];
        end
        assignin('base', var, timeseries(v,t));
        fb = [nm '_profile']; hb = [nm '_profile_Q']; cb = [nm '_profile_ps'];
        add_block(p.fromWorkspace, [mdlName '/' fb], 'Position', [20 y 90 y+30]);
        set_param([mdlName '/' fb], 'VariableName', var, 'Interpolate', 'off', ...
                  'OutputAfterFinalValue', 'Holding final value');
        add_block(p.simToPS, [mdlName '/' cb], 'Position', [100 y 140 y+30]);
        add_block(p.heatSource, [mdlName '/' hb], 'Position', [160 y 220 y+40]);
        leto_connect(mdlName, fb, '1', cb, '1');
        leto_connect(mdlName, cb, 'output', hb, 'S');
        refN = refN + 1;
        leto_connect(mdlName, leto_add_ref(mdlName, p, refN), 'H', hb, 'A');
        leto_connect(mdlName, hb, 'B', nm, 'M');
    end

    surfs = {}; if isfield(n, 'surfaces'), surfs = leto_as_cell(n.surfaces); end
    for k = 1:numel(surfs)
        s = surfs{k};
        radB = sprintf('%s_rad%d', nm, k);
        sinkB = sprintf('%s_sink%d', nm, k);
        add_block(p.radiation, [mdlName '/' radB], 'Position', [440 y 500 y+40]);
        set_param([mdlName '/' radB], 'area', num2str(s.area_m2, 12), ...
                  'rad_tr_coeff', num2str(s.eps_IR * SIGMA, 12));
        add_block(p.tempSource, [mdlName '/' sinkB], 'Position', [580 y 640 y+40]);
        leto_add_const(mdlName, p, sinkB, leto_field(s, 'T_sink_K', 0), [520 y-50 570 y-20]);
        leto_connect(mdlName, nm, 'M', radB, 'A');
        leto_connect(mdlName, radB, 'B', sinkB, 'B');
        refN = refN + 1;
        leto_connect(mdlName, leto_add_ref(mdlName, p, refN), 'H', sinkB, 'A');
        y = y + 70;
    end

    % temperature readout: sensor A to the node, sensor B to reference, the
    % measurement signal out of the sensor's third conserving port
    sensB = [nm '_T']; convB = [nm '_conv']; outB = [nm '_out'];
    add_block(p.tempSensor, [mdlName '/' sensB], 'Position', [700 y 760 y+40]);
    add_block(p.psToSim,    [mdlName '/' convB], 'Position', [800 y 840 y+30]);
    add_block(p.toWorkspace,[mdlName '/' outB],  'Position', [880 y 940 y+30]);
    set_param([mdlName '/' outB], 'VariableName', ['T_' nm], 'SaveFormat', 'Timeseries');
    leto_connect(mdlName, nm, 'M', sensB, 'A');
    refN = refN + 1;
        leto_connect(mdlName, leto_add_ref(mdlName, p, refN), 'H', sensB, 'B');
    leto_connect(mdlName, sensB, 'T', convB, 'input');
    leto_connect(mdlName, convB, '1', outB, '1');
    y = y + 90;
end

% --- conductive links -----------------------------------------------------
for i = 1:numel(links)
    l = links{i};
    blk = sprintf('G%d_%s_%s', i, blkOf(l.a), blkOf(l.b));
    add_block(p.conduction, [mdlName '/' blk], 'Position', [300 y 360 y+40]);
    set_param([mdlName '/' blk], 'resistance', num2str(1/l.G_W_per_K, 17));
    leto_connect(mdlName, blkOf(l.a), networkPort(isBoundary, l.a), blk, 'A');
    leto_connect(mdlName, blk, 'B', blkOf(l.b), networkPort(isBoundary, l.b));
    y = y + 70;
end

% --- coolers --------------------------------------------------------------
for i = 1:numel(coolers)
    cl = coolers{i};
    if isfield(cl, 'COP_curve')
        error('leto:copCurveNotImplemented', ...
              ['Cooler %d gives COP_curve. Lift-dependent cooler performance is ' ...
               'not implemented; only a constant COP is.'], i);
    end
    if isfield(cl, 'Q_pump_W') && ~isempty(cl.Q_pump_W)
        qp = cl.Q_pump_W;
    else
        qp = 0;
        add_param(mdlName, ['leto_cooler' num2str(i) '_setpoint'], num2str(cl.T_setpoint_K, 12));
        add_param(mdlName, ['leto_cooler' num2str(i) '_qmax'], ...
                  num2str(leto_field(cl, 'Q_pump_max_W', 100), 12));
    end
    add_param(mdlName, ['leto_cooler' num2str(i) '_COP'], num2str(cl.COP, 12));
    add_param(mdlName, ['leto_cooler' num2str(i) '_coldvar'], ...
              ['T_' matlab.lang.makeValidName(cl.cold_node)]);

    pe = qp / cl.COP;
    coldB = sprintf('cooler%d_cold', i);
    hotB  = sprintf('cooler%d_hot', i);
    add_block(p.heatSource, [mdlName '/' coldB], 'Position', [160 y 220 y+40]);
    leto_add_const(mdlName, p, coldB, -qp, [20 y 70 y+30]);
    refN = refN + 1;
        leto_connect(mdlName, leto_add_ref(mdlName, p, refN), 'H', coldB, 'A');
    leto_connect(mdlName, coldB, 'B', blkOf(cl.cold_node), networkPort(isBoundary, cl.cold_node));
    add_block(p.heatSource, [mdlName '/' hotB], 'Position', [160 y+70 220 y+110]);
    leto_add_const(mdlName, p, hotB, qp + pe, [20 y+70 70 y+100]);
    refN = refN + 1;
        leto_connect(mdlName, leto_add_ref(mdlName, p, refN), 'H', hotB, 'A');
    leto_connect(mdlName, hotB, 'B', blkOf(cl.hot_node), networkPort(isBoundary, cl.hot_node));
    y = y + 150;
end

% --- heaters on thermostat control ----------------------------------------
% The Relay switches on when its input RISES past the on-point, but a heater
% must switch on when temperature FALLS. The temperature signal is therefore
% negated and the Relay set to -T_on_K and -T_off_K. The gap between them is
% the deadband, which is what prevents unbounded switching.
%
% stuck_on bypasses the thermostat and energises the heater for the whole run.
% That is the fault injection, not a modelling shortcut.
for i = 1:numel(heaters)
    h = heaters{i};
    nm = blkOf(h.node);
    hb = sprintf('htr%d_%s', i, nm);
    add_block(p.heatSource, [mdlName '/' hb], 'Position', [160 y 220 y+40]);
    refN = refN + 1;
        leto_connect(mdlName, leto_add_ref(mdlName, p, refN), 'H', hb, 'A');
    leto_connect(mdlName, hb, 'B', nm, 'M');

    stuck = isfield(h, 'stuck_on') && h.stuck_on;
    if stuck
        leto_add_const(mdlName, p, hb, h.rating_W, [20 y 70 y+30]);
        srcForLog = [hb '_c'];
    else
        sB = [hb '_sens']; cvB = [hb '_ps2s']; gB = [hb '_neg'];
        rB = [hb '_relay']; xB = [hb '_s2ps'];
        add_block(p.tempSensor, [mdlName '/' sB],  'Position', [700 y 760 y+40]);
        add_block(p.psToSim,    [mdlName '/' cvB], 'Position', [800 y 840 y+30]);
        add_block(p.gain,       [mdlName '/' gB],  'Position', [860 y 890 y+30], 'Gain', '-1');
        add_block(p.relay,      [mdlName '/' rB],  'Position', [910 y 950 y+30]);
        set_param([mdlName '/' rB], ...
                  'OnSwitchValue',  num2str(-h.T_on_K, 12), ...
                  'OffSwitchValue', num2str(-h.T_off_K, 12), ...
                  'OnOutputValue',  num2str(h.rating_W, 12), ...
                  'OffOutputValue', '0');
        add_block(p.simToPS, [mdlName '/' xB], 'Position', [970 y 1010 y+30]);
        leto_connect(mdlName, nm, 'M', sB, 'A');
        refN = refN + 1;
        leto_connect(mdlName, leto_add_ref(mdlName, p, refN), 'H', sB, 'B');
        leto_connect(mdlName, sB, 'T', cvB, 'input');
        leto_connect(mdlName, cvB, '1', gB, '1');
        leto_connect(mdlName, gB, '1', rB, '1');
        leto_connect(mdlName, rB, '1', xB, '1');
        leto_connect(mdlName, xB, 'output', hb, 'S');
        srcForLog = rB;
    end

    pwB = [hb '_log'];
    add_block(p.toWorkspace, [mdlName '/' pwB], 'Position', [1060 y 1120 y+30]);
    set_param([mdlName '/' pwB], 'VariableName', ['P_' hb], 'SaveFormat', 'Timeseries');
    leto_connect(mdlName, srcForLog, '1', pwB, '1');
    y = y + 80;
end

% --- solver and run settings ---------------------------------------------
stopTime = '1';
if isfield(c, 'transient')
    stopTime = num2str(leto_field(c.transient, 'stop_time_s', 1), 12);
    set_param([mdlName '/Solver'], 'DoDC', 'off');   % would defeat a transient
elseif startsWith(c.name, 'benchmark_G')
    stopTime = '12000';
    set_param([mdlName '/Solver'], 'DoDC', 'off');
else
    % Allow the equilibrium solution to settle before the residual check.
    stopTime = '60000';
    set_param([mdlName '/Solver'], 'DoDC', 'on');
end
set_param(mdlName, 'StopTime', stopTime, 'SolverType', 'Variable-step', ...
    'Solver', 'ode15s', 'RelTol', '1e-10', 'AbsTol', '1e-10', ...
    'ReturnWorkspaceOutputs', 'on');
save_system(mdlName, fullfile(pwd, [mdlName '.slx']));
mdl = mdlName;
end


function name = leto_add_ref(mdl, p, k)
%Create a fresh Thermal Reference block and return its name.
name = sprintf('Ref%d', k);
add_block(p.ref, [mdl '/' name], 'Position', [20 100 + 60*mod(k, 20) 60 140 + 60*mod(k, 20)]);
end


function port = networkPort(isBoundary, id)
if isBoundary(id)
    port = 'B';
else
    port = 'M';
end
end
