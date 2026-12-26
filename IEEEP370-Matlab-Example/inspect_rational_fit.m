% Inspect MATLAB rational fit details
cd('c:\Users\Aditya Mukherjee\Documents\Electronics\Antigravity_Projects\IEEE-P370_Python-App\IEEEP370-Matlab-Example');
addpath(genpath('.'));

s_2xthru = sparameters('2X-De-embed-validation_2X_THRU_FIX_FIX_noDC.s2p');
f = s_2xthru.Frequencies.';
s = s_2xthru.Parameters;

if f(1) == 0
    f = f(2:end);
    s = s(:,:,2:end);
end

n = length(f);
s11 = squeeze(s(1,1,:));
s21 = squeeze(s(2,1,:));
dcs21 = dc_interp(s21,f);
t21 = fftshift(ifft(makeSymmetric([dcs21;s21]),'symmetric'));
[~,x] = max(t21);

dcs11 = DC(s11,f);
t11 = fftshift(ifft(makeSymmetric([dcs11;s11]),'symmetric'));
step11 = makeStep(t11);
z11 = -50.*(step11 + 1)./(step11 - 1);
z11x = z11(x);

temp = sparameters(s,f,50);
temp = sparameters(temp,z11x);
sr = temp.Parameters;

s11r = squeeze(sr(1,1,:));
s22r = squeeze(sr(2,2,:));

dcs11r = DC(s11r,f);
dcs22r = DC(s22r,f);

fitParams = {"Tolerance",-500,'TendsToZero',false};
r11 = rational([0 f],[dcs11r;s11r],fitParams{:});
r22 = rational([0 f],[dcs22r;s22r],fitParams{:});

fprintf('MATLAB Rational Fit S11r:\n');
fprintf('  Number of Poles: %d\n', length(r11.Poles));
fprintf('  Delay (s): %.6e\n', r11.Delay);
fprintf('  Poles:\n');
disp(r11.Poles);
fprintf('  Residues:\n');
disp(squeeze(r11.Residues));

fprintf('MATLAB Rational Fit S22r:\n');
fprintf('  Number of Poles: %d\n', length(r22.Poles));
fprintf('  Delay (s): %.6e\n', r22.Delay);

Ts = 1/f(end);
tn = Ts*round((x-length(t21)/2)/2);
fprintf('Gate start time tn (s): %.6e\n', tn);
