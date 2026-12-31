clear;
clc; 

thrustangle_range = 90:10:170;
time_to_tli = zeros(size(thrustangle_range,2),size(thrustangle_range,2));
dv_to_tli = zeros(size(thrustangle_range,2),size(thrustangle_range,2));

%% simulating

for iter1 = 1:size(thrustangle_range,2)
    for iter2 = 1:size(thrustangle_range,2)
        phi_t_min = thrustangle_range(1,iter1);
        phi_t_max = thrustangle_range(1,iter2);
        gto_tli_electric;
        time_to_tli(iter1,iter2) = t_final;
        dv_to_tli(iter1,iter2) = dv_used;
    end
end

%% plotting 

figure
surf(thrustangle_range,thrustangle_range,dv_to_tli);

figure
surf(thrustangle_range,thrustangle_range,time_to_tli);