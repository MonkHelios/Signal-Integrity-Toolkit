function plotComparisonDUT(sdataDUT_deembed,sdataDUT,freqFDF,freqDUT,varargin)

narginchk(4,5)
if nargin==5
    locationString = varargin{1};
else
    locationString = "northwest";
end

hAx = subplot(2,2,1);hold(hAx,"on")
plot(hAx,freqFDF,db(squeeze(sdataDUT_deembed(1,1,:))))
plot(hAx,freqDUT,db(squeeze(sdataDUT(1,1,:))))
legend(hAx,"De-embedded","Original",Location=locationString)
title("S11"),xlabel("Frequency (Hz)"),ylabel("Magnitude (dB)")

hAx = subplot(2,2,2);hold(hAx,"on")
plot(hAx,freqFDF,db(squeeze(sdataDUT_deembed(1,2,:))))
plot(hAx,freqDUT,db(squeeze(sdataDUT(1,2,:))))
legend(hAx,"De-embedded","Original",Location=locationString)
title("S12"),xlabel("Frequency (Hz)"),ylabel("Magnitude (dB)")

hAx = subplot(2,2,3);hold(hAx,"on")
plot(hAx,freqFDF,db(squeeze(sdataDUT_deembed(2,1,:))))
plot(hAx,freqDUT,db(squeeze(sdataDUT(2,1,:))))
legend(hAx,"De-embedded","Original",Location=locationString)
title("S21"),xlabel("Frequency (Hz)"),ylabel("Magnitude (dB)")

hAx = subplot(2,2,4);hold(hAx,"on")
plot(hAx,freqFDF,db(squeeze(sdataDUT_deembed(2,2,:))))
plot(hAx,freqDUT,db(squeeze(sdataDUT(2,2,:))))
legend(hAx,"De-embedded","Original",Location=locationString)
title("S22"),xlabel("Frequency (Hz)"),ylabel("Magnitude (dB)")

end