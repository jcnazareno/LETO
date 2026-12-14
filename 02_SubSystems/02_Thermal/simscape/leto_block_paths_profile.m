function p = leto_block_paths_profile()
%LETO_BLOCK_PATHS Simscape library paths used by the model builder.
%
%   These are the Simscape Foundation Library paths. They are stable across
%   recent releases but are the FIRST thing to check if add_block errors:
%   open the Library Browser, right-click the block, "Add to Model", then
%   use gcb to print its true path and correct the entry here.
%
%   Every library dependency of this toolchain is in this one function, by
%   design, so a release difference is a one-file fix.

p.solver      = 'nesl_utility/Solver Configuration';
p.ref         = 'fl_lib/Thermal/Thermal Elements/Thermal Reference';
p.mass        = 'fl_lib/Thermal/Thermal Elements/Thermal Mass';
p.conduction  = 'fl_lib/Thermal/Thermal Elements/Thermal Resistance';
p.radiation   = 'fl_lib/Thermal/Thermal Elements/Radiative Heat Transfer';
p.heatSource  = 'fl_lib/Thermal/Thermal Sources/Controlled Heat Flow Rate Source';
p.tempSource  = 'fl_lib/Thermal/Thermal Sources/Controlled Temperature Source';
p.tempSensor  = 'fl_lib/Thermal/Thermal Sensors/Temperature Sensor';
p.constant    = 'simulink/Sources/Constant';
p.fromWorkspace = 'simulink/Sources/From Workspace';
p.simToPS     = 'nesl_utility/Simulink-PS Converter';
p.psToSim     = 'nesl_utility/PS-Simulink Converter';
p.toWorkspace = 'simulink/Sinks/To Workspace';
p.relay       = 'simulink/Discontinuities/Relay';
p.gain        = 'simulink/Math Operations/Gain';
end
