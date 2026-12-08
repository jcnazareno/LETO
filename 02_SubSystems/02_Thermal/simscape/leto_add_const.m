function leto_add_const(mdl, p, targetBlk, value, pos)
%LETO_ADD_CONST Drive a physical source block with a constant value.
%
%   Ideal Heat Flow Source and Ideal Temperature Source take a physical signal
%   input, so a Simulink Constant passes through a Simulink-PS Converter first.
%   Both blocks expose three conserving ports — thermal A, thermal B, and the
%   control signal — so the control port is the third.

cb = [targetBlk '_c'];
xb = [targetBlk '_x'];
add_block(p.constant, [mdl '/' cb], 'Position', pos, 'Value', num2str(value, 12));
add_block(p.simToPS,  [mdl '/' xb], 'Position', pos + [60 0 60 0]);
leto_connect(mdl, cb, '1', xb, '1');
leto_connect(mdl, xb, 'output', targetBlk, 'S');
end
