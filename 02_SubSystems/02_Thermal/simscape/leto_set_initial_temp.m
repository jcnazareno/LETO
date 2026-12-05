function leto_set_initial_temp(block, temperature_K)
% Require the requested initial condition for transient runs.
set_param(block, 'T', num2str(temperature_K,17), 'T_unit','K', ...
    'T_specify','on', 'T_priority','High');
end
