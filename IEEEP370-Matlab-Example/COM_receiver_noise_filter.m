function Hr = COM_receiver_noise_filter(f,fr)
% This is a helper function for the IEEE P370 function compare_s2x_fdf_tdr.
% This helper function is missing from compare_s2x_fdf_tdr, but it is
% embedded within other IEEE P370 functions, so it is replicated in this
% example as a helper function to allow compare_s2x_fdf_tdr to run.

% reciever filter in COM defined by eq 93A-20
if size(f,1) == 1
    f = f';
end
f = f/1e9;
fdfr = f./fr;
Hr = 1./(1 - 3.414214.*(fdfr).^2 + fdfr.^4 + 1i.*2.613126.*(fdfr - fdfr.^3)); % eq 93A-20
end