function ts = leto_signal(out, name)
if ~isa(out, 'Simulink.SimulationOutput') || ~any(strcmp(out.who, name))
    error('leto:missingSignal', 'Signal %s was not logged by this run.', name);
end
ts = out.get(name);
end
