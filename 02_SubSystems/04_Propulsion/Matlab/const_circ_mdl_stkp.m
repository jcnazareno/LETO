% model the sun-earth-moon system as a constrained circular model -> estimate pertubations by sun and earth to simulate
% effect of different sk means. 

%% declerations and boundary conditions

clear;
clc;

GM_sun = 132712440041.93938;
GM_earth = 398600.435436;
GM_moon = 4902.800066;

D_earth_moon = 385000; %km
D_sun_earth = 149597870.7; %km
P_earth = 365.256363004; %days
P_moon = 27.322; %days
incl_moon = deg2rad(5.15); %deg to eclipic
rad_moon = 1737.4; %km 
rad_earth = 6371; %km
h_orbit = 3000; %km
m_sat = 240; %kg

w_E = 2*pi*1/(P_earth*24*60*60);
w_M = 2*pi*1/(P_moon*24*60*60);

% simulation parameters

dt =  100; %s
t_tot_d = 365; %days
t_tot = t_tot_d * 24 * 60 * 60; %s

%% simulation initialization

R_earth = zeros(t_tot/dt+1,4);
R_moon = zeros(t_tot/dt+1,4);
State_sat = zeros(t_tot/dt+1,7);

t = 0;
r_earth = D_sun_earth * [cos(w_E*t),sin(w_E*t),0];
r_moon = r_earth + D_earth_moon * [cos(incl_moon)*cos(w_M*t),sin(w_M*t),sin(incl_moon)*cos(w_M*t)];
R_earth(1,:) = [r_earth,t];
R_moon(1,:) = [r_moon,t];

%% satelite initial state vector in moon fixed refenrence frame

v_orbit = sqrt(GM_moon/(rad_moon+h_orbit));
state_sat_moon = [-rad_moon-h_orbit,0,0,0,0,v_orbit];

% transformation to sun fixed

v_moon = D_sun_earth * [-w_E*sin(w_E*t),w_E*cos(w_E*t),0] + D_earth_moon * [-cos(incl_moon)*w_M*sin(w_M*t),w_M*cos(w_M*t),sin(incl_moon)*w_M*sin(w_M*t)];
State_sat(1,:) = [state_sat_moon(1:3)+r_moon,state_sat_moon(4:6)+v_moon,t];

%% simulation in sun fixed non rotating reference frame

a_sat = GM_moon * (r_moon-State_sat(1,1:3))/(norm(r_moon-State_sat(1,1:3))^3) + GM_earth * (r_earth-State_sat(1,1:3))/(norm(r_earth-State_sat(1,1:3))^3) + GM_sun * (-State_sat(1,1:3))/(norm(-State_sat(1,1:3))^3);

for i = 1:(t_tot/dt)
    t = i*dt;
    F_t = 0;
    v_sat = State_sat(i,4:6) + 0.5*a_sat*dt;
    r_sat = State_sat(i,1:3) + v_sat*dt;
    r_earth = D_sun_earth * [cos(w_E*t),sin(w_E*t),0];
    r_moon = r_earth + D_earth_moon * [cos(incl_moon)*cos(w_M*t),sin(w_M*t),sin(incl_moon)*cos(w_M*t)];
    a_sat = GM_moon * (r_moon-r_sat)/(norm(r_moon-r_sat)^3) + GM_earth * (r_earth-r_sat)/(norm(r_earth-r_sat)^3) + GM_sun * (-r_sat)/(norm(-r_sat)^3) + F_t/m_sat;
    State_sat(1+i,:) = [r_sat,v_sat+0.5*a_sat*dt,t];
    R_earth(1+i,:) = [r_earth,t];
    R_moon(1+i,:) = [r_moon,t];
end

%% plottiong sun-centric

% hold on
% axis equal
% plot3(R_earth(:,1),R_earth(:,2),R_earth(:,3));
% plot3(R_moon(:,1),R_moon(:,2),R_moon(:,3));
% plot3(State_sat(:,1),State_sat(:,2),State_sat(:,3));
% hold off

%% plotting moon-centric

figure('Name','Orbit moon-centric')
plot3(State_sat(:,1)-R_moon(:,1),State_sat(:,2)-R_moon(:,2),State_sat(:,3)-R_moon(:,3));
axis equal

r_rel = State_sat(:,1:3) - R_moon(:,1:3);
altitude = vecnorm(r_rel, 2, 2) - rad_moon;

figure('Name','Orbital altitude')
plot(State_sat(:,7), altitude)
xlabel('Time')
ylabel('Altitude above lunar surface')
grid on