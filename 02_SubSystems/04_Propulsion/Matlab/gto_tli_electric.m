%clc;
%clear;

%% declarations

% critical simulation parameters (can be defined in optimizer function later and then inherited)

dt_leapfrog = 10; %s
size_prealloc = 100000; % number of preallocation chunks
recording_interval = 10; % log leapfrog steps only periodically
Log = 0; %toggle data logging
%phi_t_min = 160; %thrusting angle
% = 90;
%phi_t_fixed = 178;
orbit_number = 10000; %number of orbits that are to be simulated

% constants

GM_earth = 398600.435436;
r_Earth = 6371; %km
r_Moon = 1737.4; %km
d_Moon = 385000; %km
per_ini = 400; %km
ap_ini = 35000; %km
ecc_ini = (ap_ini - per_ini)/(ap_ini + per_ini + 2*r_Earth);
h_targ_moon = 2600; %km
g0 = 9.81; %m/s^2

% spacecraft parameters

M_ini = 220; %kg
F_T = 0.07; %N
ISP = 1700; %s

% initial orbit calculation

e_ini = -GM_earth/(ap_ini+per_ini+2*r_Earth);
v_ap_ini = sqrt(2*(e_ini+GM_earth/(ap_ini+r_Earth)));

% target orbit calculation

e_targ = -GM_earth/(d_Moon+per_ini+r_Earth+r_Moon+h_targ_moon);
ap_targ = d_Moon + r_Moon + h_targ_moon;
ecc_targ = (ap_targ - per_ini - r_Earth)/(ap_targ + per_ini + r_Earth);

%% sim initialization; start satellite at apogee of GTO

sat_state_ini = [ap_ini+r_Earth,0,0,0,v_ap_ini,0,ap_ini+r_Earth]; %rx,ry,rz,vx,vy,vz,|r|-> append by t for full matrix
throt = 0;
m = M_ini;
achieved_orbit = 0;
achieved_energy = 0;
prop_steps = 10; % number of angle steps to propagate r(phi)
if Log == 1
    k = 1; % running index for allocation
    sat_state = zeros(size_prealloc,8);
    sat_state(1,:) = [sat_state_ini,0];
end
a = -GM_earth*sat_state_ini(1:3)/sat_state_ini(7)^3;
r = sat_state_ini(1:3);
v = sat_state_ini(4:6);
t = 0;
h = cross(r,v);
ecc = cross(v,h)/GM_earth -r/norm(r);

%% sim; leapfrog for thrust phase, conic section for two body orbit

for i = 1:orbit_number
    phi_t = phi_t_min + (norm(ecc)-ecc_ini)/(ecc_targ-ecc_ini)*(phi_t_max-phi_t_min);
    %phi_t = phi_t_fixed;
    e_orbit = norm(v)^2/2 - GM_earth/norm(r);
    sma = -GM_earth/(2*e_orbit);
    phi_start = atan2(dot(cross(ecc,r),h/norm(h)),dot(ecc,r));
    phi_start = mod(phi_start,2*pi);
    phi_end = 2*pi - deg2rad(phi_t);
    if achieved_orbit == 1
        phi_end = pi;
    end
    phi = [phi_start,phi_end];
    e = norm(ecc);
    E = atan2(sqrt(1-e^2)*sin(phi), e+cos(phi));
    M = E-e*sin(E);
    dt_coast = sqrt(sma^3/GM_earth)*mod(M(2)-M(1),2*pi);
    theta = phi_start;
    for j = 1:prop_steps
        theta = theta + mod(phi_end-phi_start,2*pi)/prop_steps;
        r_norm = (norm(h)^2/GM_earth)/(1+e*cos(theta));
        e_hat = ecc/norm(ecc);
        q_hat = cross(h/norm(h),e_hat);
        r = r_norm*(cos(theta)*e_hat + sin(theta)*q_hat);
        if Log == 1
            k = k+1;
            if mod(k,size_prealloc) == 0
                sat_state = [sat_state;zeros(size_prealloc,8)];
            end
            sat_state(k,:) = [r,0,0,0,r_norm,t+j*dt_coast/prop_steps];
        end
    end

    if achieved_orbit == 1
        break
    end
    v = GM_earth/norm(h) * ...
        (-sin(phi_end)*e_hat + ...
        (norm(ecc)+cos(phi_end))*q_hat);
    t = t + dt_coast;
    throt = 1;
    a = -GM_earth*r/(norm(r)^3) + throt*F_T/(1000*m)*v/norm(v);
    %leapfrog only for thrusting section
    while true
        j = j+1;
        v = v + 0.5*a*dt_leapfrog;
        r = r + v*dt_leapfrog;
        a = -GM_earth*r/(norm(r)^3) + throt*F_T/(1000*m)*v/norm(v);
        v = v + 0.5*a*dt_leapfrog;
        t = t+dt_leapfrog;
        m = m-(dt_leapfrog*throt*F_T)/(ISP*g0);
        h = cross(r,v);
        ecc = cross(v,h)/GM_earth -r/norm(r);
        e_orbit = norm(v)^2/2 - GM_earth/norm(r);
        if mod(j,recording_interval) == 0 && Log == 1
            k = k+1;
            if mod(k,size_prealloc) == 0
                sat_state = [sat_state;zeros(size_prealloc,8)];
            end
            sat_state(k,:) = [r,v,norm(r),t];
        end

        % First criterion: orbital energy
        if achieved_energy == 0
            if e_orbit >= e_targ
                achieved_energy = 1;
            end
        end

        % Second criterion: projected apogee
        if achieved_energy == 1

            sma = -GM_earth/(2*e_orbit);
            ap = sma*(1+norm(ecc));

            if ap >= ap_targ
                achieved_orbit = 1;
                break
            end

        end
        phi_now = atan2d(dot(cross(ecc,r),h/norm(h)), ...
            dot(ecc,r));

        if phi_now >= phi_t
            break
        end
    end
    throt = 0;
    
end

if Log == 1
    sat_state = sat_state(any(sat_state,2),:);
end


%% plotting

m_final = m;
t_final = t/(60*60*24);
dv_used = ISP*g0*log(M_ini/m_final);


if Log == 1
    figure
    plot(sat_state(:,1),sat_state(:,2));
    axis equal
    
    figure
    plot(sat_state(:,8),sat_state(:,7));
end