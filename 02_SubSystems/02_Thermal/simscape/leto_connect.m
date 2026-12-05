function leto_connect(model, blockA, portA, blockB, portB)
% Simulink signal ports are numeric. Simscape ports use documented names.
if all(isstrprop(portA,'digit')) && all(isstrprop(portB,'digit'))
    add_line(model, [blockA '/' portA], [blockB '/' portB], 'autorouting','on');
else
    simscape.addConnection([model '/' blockA], portA, [model '/' blockB], portB);
end
end
