% MATLAB Run Validation and Export Script
cd('c:\Users\Aditya Mukherjee\Documents\Electronics\Antigravity_Projects\IEEE-P370_Python-App\IEEEP370-Matlab-Example');
addpath(genpath('.'));

s_2xthru = sparameters('2X-De-embed-validation_2X_THRU_FIX_FIX_noDC.s2p');
s_fdf = sparameters('2X-De-embed-validation_FIX_DUT_FIX_noDC.s2p');
s_dut_orig = sparameters('2X-De-embed-validation_DUT_noDC.s2p');

[s_side1, s_side2] = IEEEP3702xThru_ModifiedTimeGate(s_2xthru);

t_fdf = s_fdf.Parameters;
t1 = s_side1.Parameters;
t2 = s_side2.Parameters;

n_freq = length(s_fdf.Frequencies);
s_deemb = zeros(2,2,n_freq);

for i = 1:n_freq
    T_fdf = s2t(t_fdf(:,:,i));
    T_s1 = s2t(t1(:,:,i));
    T_s2 = s2t(t2(:,:,i));
    T_dut = inv(T_s1) * T_fdf * inv(T_s2);
    s_deemb(:,:,i) = t2s(T_dut);
end

s_ref = s_dut_orig.Parameters;

err_s11 = 20*log10(abs(s_deemb(1,1,:) - s_ref(1,1,:)) + 1e-12);
err_s21 = 20*log10(abs(s_deemb(2,1,:) - s_ref(2,1,:)) + 1e-12);
err_s12 = 20*log10(abs(s_deemb(1,2,:) - s_ref(1,2,:)) + 1e-12);
err_s22 = 20*log10(abs(s_deemb(2,2,:) - s_ref(2,2,:)) + 1e-12);

s_side1_params = s_side1.Parameters;
s_side2_params = s_side2.Parameters;
freqs = s_2xthru.Frequencies;

save('matlab_ref_data.mat', 's_deemb', 's_ref', 's_side1_params', 's_side2_params', ...
     'freqs', 'err_s11', 'err_s21', 'err_s12', 'err_s22', '-append');

fprintf('MATLAB Continuous Time Gate Error Metrics:\n');
fprintf('  S11 Error -> Max: %.2f dB, Mean: %.2f dB, RMS: %.2f dB\n', max(err_s11(:)), mean(err_s11(:)), rms(err_s11(:)));
fprintf('  S21 Error -> Max: %.2f dB, Mean: %.2f dB, RMS: %.2f dB\n', max(err_s21(:)), mean(err_s21(:)), rms(err_s21(:)));
fprintf('  S12 Error -> Max: %.2f dB, Mean: %.2f dB, RMS: %.2f dB\n', max(err_s12(:)), mean(err_s12(:)), rms(err_s12(:)));
fprintf('  S22 Error -> Max: %.2f dB, Mean: %.2f dB, RMS: %.2f dB\n', max(err_s22(:)), mean(err_s22(:)), rms(err_s22(:)));
