function q = leto_absorbed(node)
%LETO_ABSORBED Absorbed environmental load on one node, in W.
%
%       sum over surfaces of A*(alpha_IR*q_IR + alpha_s*(q_solar + q_albedo))
%   Incident fluxes are prescribed inputs, so this is a constant heat load
%   rather than a Simscape element.

q = 0;
if ~isfield(node, 'surfaces'), return; end
surfs = leto_as_cell(node.surfaces);
for k = 1:numel(surfs)
    s = surfs{k};
    g = @(f) ternary(isfield(s, f), @() s.(f), 0);
    shortWave = g('q_inc_solar_W_per_m2') + g('q_inc_albedo_W_per_m2');
    q = q + s.area_m2 * (s.alpha_IR * g('q_inc_IR_W_per_m2') + g('alpha_s') * shortWave);
end
end

function v = ternary(cond, fTrue, vFalse)
if cond, v = fTrue(); else, v = vFalse; end
end
