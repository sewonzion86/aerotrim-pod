clear; close all; clc;

mass_kg = 10;
J_kgm2 = 0.25;
rhoMultiplier = 1.0;
torquePerDegree_Nm = 0.11e-6;
maxVane_deg = 30;
maxRate_deg_s = 3;
initialError_deg = 12;
initialRate_deg_s = 0;

wn_rad_s = 0.004;
zeta = 0.8;
Kp = J_kgm2 * wn_rad_s^2;
Kd = 2 * zeta * J_kgm2 * wn_rad_s;

dt_s = 0.25;
duration_s = 3600;
t_s = (0:dt_s:duration_s)';
N = length(t_s);
theta_rad = zeros(N,1); omega_rad_s = zeros(N,1);
vane_deg = zeros(N,1); torque_Nm = zeros(N,1);
theta_rad(1) = deg2rad(initialError_deg);
omega_rad_s(1) = deg2rad(initialRate_deg_s);

for k = 1:N-1
    requestedTorque = -Kp*theta_rad(k) - Kd*omega_rad_s(k);
    requestedVane = requestedTorque / (torquePerDegree_Nm * rhoMultiplier);
    requestedVane = max(-maxVane_deg, min(maxVane_deg, requestedVane));
    maxStep = maxRate_deg_s * dt_s;
    vane_deg(k+1) = vane_deg(k) + max(-maxStep, min(maxStep, requestedVane-vane_deg(k)));
    torque_Nm(k) = torquePerDegree_Nm * rhoMultiplier * vane_deg(k);
    omega_rad_s(k+1) = omega_rad_s(k) + (torque_Nm(k)/J_kgm2)*dt_s;
    theta_rad(k+1) = theta_rad(k) + omega_rad_s(k+1)*dt_s;
end
torque_Nm(end) = torquePerDegree_Nm * rhoMultiplier * vane_deg(end);

theta_deg = rad2deg(theta_rad);
omega_deg_s = rad2deg(omega_rad_s);
settleIndex = find(abs(theta_deg) <= 0.5 & abs(omega_deg_s) <= 0.02, 1, 'first');
if isempty(settleIndex), settling_s = NaN; else, settling_s = t_s(settleIndex); end

results = table(t_s, theta_deg, omega_deg_s, vane_deg, torque_Nm, ...
    'VariableNames', {'time_s','attitude_error_deg','angular_rate_deg_s','differential_vane_deg','aero_torque_Nm'});
writetable(results, 'aerotrim_simulation_results.csv');

figure('Color','w','Position',[100 100 900 700]);
subplot(3,1,1); plot(t_s/60,theta_deg,'LineWidth',1.5); grid on; ylabel('Error (deg)'); title('AeroTrim Pod closed-loop response');
subplot(3,1,2); plot(t_s/60,vane_deg,'LineWidth',1.5); grid on; ylabel('Vane command (deg)');
subplot(3,1,3); plot(t_s/60,torque_Nm*1e6,'LineWidth',1.5); grid on; ylabel('Torque (uN m)'); xlabel('Time (min)');
saveas(gcf,'aerotrim_simulation_plots.png');

fprintf('Mass: %.1f kg | Inertia: %.3f kg m^2\n', mass_kg, J_kgm2);
fprintf('Final attitude error after %.0f min: %.3f deg\n', duration_s/60, theta_deg(end));
if isnan(settling_s)
    fprintf('0.5 deg settling criterion was not reached. Increase authority or simulation duration.\n');
else
    fprintf('0.5 deg settling time: %.1f min\n', settling_s/60);
end
