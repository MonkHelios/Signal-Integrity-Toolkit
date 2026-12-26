function [step] = makeStep(impulse)
% This is a helper function for the IEEE P370 function compare_s2x_fdf_tdr.
% This helper function is missing from compare_s2x_fdf_tdr, but it is
% embedded within other IEEE P370 functions, so it is replicated in this
% example as a helper function to allow compare_s2x_fdf_tdr to run.

ustep = ones(length(impulse),1);
step = conv(ustep,impulse);
step = step(1:length(impulse));
end