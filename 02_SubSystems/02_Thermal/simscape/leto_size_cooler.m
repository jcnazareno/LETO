function [qPump, reached] = leto_size_cooler(mdl, coolerIdx, target_K, qMax_W)
%LETO_SIZE_COOLER Find the pumped heat that holds a cooler's cold node at a target.
%
%   [qPump, reached] = LETO_SIZE_COOLER(mdl, coolerIdx, target_K, qMax_W)
%
%   A setpoint cooler specifies the temperature it must hold rather than the
%   heat it pumps, so the pumped heat has to be solved for. This bisects on it,
%   re-simulating the already-built model each iteration: the pumped heat is a
%   Constant block, so only set_param and sim are repeated, never the build.
%
%   reached is false when the target is unreachable within qMax_W. That happens
%   when the hot side sits at or above the target, where a stiffer cooler drives
%   the cold node toward the hot side instead of toward the setpoint. It is
%   reported rather than returned as a large number, because no amount of
%   pumping would close it.
%
%   Replaces the earlier arrangement where this sizing was done outside MATLAB.
%   Keeping it here means a setpoint case runs from a clean MATLAB session with
%   no external input.

if nargin < 4, qMax_W = 100; end
blk = sprintf('%s/cooler%d_cold_c', mdl, coolerIdx);
hotBlk = sprintf('%s/cooler%d_hot_c', mdl, coolerIdx);
cop = leto_cooler_cop(mdl, coolerIdx);

    function T = coldTemp(q)
        set_param(blk, 'Value', num2str(-q, 12));
        set_param(hotBlk, 'Value', num2str(q + q / cop, 12));
        o = sim(mdl);
        ts = leto_signal(o, leto_cold_node_var(mdl, coolerIdx));
        if isa(ts, 'timeseries'), T = ts.Data(end); else, T = ts(end); end
    end

if coldTemp(0) <= target_K
    qPump = 0; reached = true;
    fprintf('  cooler %d: target %.2f K already met passively, Q_pump = 0 W\n', ...
            coolerIdx, target_K);
    return
end
if coldTemp(qMax_W) > target_K
    qPump = qMax_W; reached = false;
    fprintf(['  cooler %d: target %.2f K NOT REACHED at the %.1f W pumping bound; ' ...
             'the hot side is not cold enough for more pumping to help\n'], ...
            coolerIdx, target_K, qMax_W);
    return
end

lo = 0; hi = qMax_W;
for k = 1:40
    mid = 0.5 * (lo + hi);
    if coldTemp(mid) > target_K, lo = mid; else, hi = mid; end
    if (hi - lo) < 1e-4, break; end
end
qPump = hi; reached = true;
set_param(blk, 'Value', num2str(-qPump, 12));
set_param(hotBlk, 'Value', num2str(qPump + qPump / cop, 12));
fprintf('  cooler %d: Q_pump = %.4f W holds %.2f K, hot-side load %.4f W\n', ...
        coolerIdx, qPump, target_K, qPump * (1 + 1 / cop));
end


function cop = leto_cooler_cop(mdl, idx)
%Recover the COP recorded on the model when it was built.
cop = str2double(get_param(mdl, ['leto_cooler' num2str(idx) '_COP']));
end


function v = leto_cold_node_var(mdl, idx)
%Recover the cold node's logged variable name, recorded at build time.
v = get_param(mdl, ['leto_cooler' num2str(idx) '_coldvar']);
end
