clc;
clear;

M_sat = 135; %kg

%delta v target
dv_targ = 3500; %m/s

%define an engine
isp = 300; %s
T = 10000; %N

%calculate engine engine constant c
c = exp(dv_targ/(9.81*isp));

%range kickstage mass fraction
M_wet_range = zeros(26,3);
for i = 75:100
    mf = i/100;
    M_wet = M_sat * (c-1)/((mf-1)*c+1);
    t_burn = M_wet*mf*9.81*isp/T;
    M_wet_range(i-74,:) = [mf,M_wet,t_burn];
end

%plotting
figure
plot(M_wet_range(:,1),M_wet_range(:,2));

figure
plot(M_wet_range(:,1),M_wet_range(:,3));