clear;
clc;

GM_earth = 398600.435436;
h_ini = 400; %km
r_earth = 6371; %km
m_sat = 259; %kg
isp = 1700; %s
f_t = 0.07; %N

sat_state_ini = [h_ini+r_earth,0,0,0,sqrt(GM_earth/(h_ini+r_earth)),0];

t_tot = 400*24*60*60;
dt = 200; %s

sat_state(1,:) = [sat_state_ini,0,m_sat];
a_g = -sat_state_ini(1:3) * GM_earth/(norm(sat_state_ini(1:3))^3);

for i = 1:(t_tot/dt)
    v = sat_state(i,4:6) + 0.5*a_g*dt;
    r = sat_state(i,1:3) + v*dt;
    a_g = -r * GM_earth/(norm(r)^3) + (f_t/(m_sat*1000))*v/norm(v);
    %a_t = norm ((f_t/m_sat)*v/norm(v))
    m_sat = m_sat - dt*f_t/(isp*9.81);
    sat_state(i+1,:) = [r,v+0.5*a_g*dt,i*dt,m_sat];
    if m_sat < 100
        v_final  = norm(v)
        time = dt*i/60/60/24
        m_sat_final = m_sat
        break
    elseif norm(v) > 0.9*sqrt(2*GM_earth/norm(r))
        v_final  = norm(v)
        time = dt*i/60/60/24
        m_sat_final = m_sat
        f_t = 0;
    end
end

%% plot

plot(sat_state(:,1),sat_state(:,2))
axis equal