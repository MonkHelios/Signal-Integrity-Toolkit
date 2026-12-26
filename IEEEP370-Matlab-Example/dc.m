function [DCpoint] = dc(s,f)
% This is a helper function for the IEEE P370 function compare_s2x_fdf_tdr.
% This helper function is missing from compare_s2x_fdf_tdr, but it is
% embedded within other IEEE P370 functions, so it is replicated in this
% example as a helper function to allow compare_s2x_fdf_tdr to run.

DCpoint = 0.002; % seed for the algorithm
err = 1; % error seed
allowedError = 1e-12; % allowable error
cnt = 0;
df = f(2) - f(1);
n = length(f);
t = linspace(-1/df,1/df,n*2+1);
[~,ts] = min(abs(t - (-3e-9)));
Hr = COM_receiver_noise_filter(f,f(end)/2);
while (err > allowedError)
    h1 = makeStep(fftshift(ifft(makeSymmetric([DCpoint;s.*Hr]),'symmetric')));
    h2 = makeStep(fftshift(ifft(makeSymmetric([DCpoint+0.001;s.*Hr]),'symmetric')));
    m = (h2(ts)-h1(ts))/0.001;
    b = h1(ts) - m*DCpoint;
    DCpoint = (0 - b)/m;
    err = abs(h1(ts) - 0);
    cnt = cnt+1;
end
end

function [symmetric] = makeSymmetric(nonsymmetric)
% [symmetric] = makeSymmetric(nonsymmetric)
% this takes the nonsymmetric frequency domain input and makes it
% symmetric.
%
% The function assumes the DC point is in the nonsymmetric data

symmetric_abs = [abs(nonsymmetric); flip(abs(nonsymmetric(2:end)))];
symmetric_ang = [angle(nonsymmetric); -flip(angle(nonsymmetric(2:end)))];
symmetric = symmetric_abs.*exp(1i.*symmetric_ang);
end