function plotErrorDUT(sdataDUT_deembed,sdataDUT,freqFDF)

hAx = subplot(2,2,1);
plot(hAx,freqFDF,db(squeeze(sdataDUT_deembed(1,1,:)-sdataDUT(1,1,:))))
title("S11"),xlabel("Frequency (Hz)"),ylabel("Absolute error (dB)")

hAx = subplot(2,2,2);hold(hAx,"on")
plot(hAx,freqFDF,db(squeeze(sdataDUT_deembed(1,2,:)-sdataDUT(1,2,:))))
title("S12"),xlabel("Frequency (Hz)"),ylabel("Absolute error (dB)")

hAx = subplot(2,2,3);hold(hAx,"on")
plot(hAx,freqFDF,db(squeeze(sdataDUT_deembed(2,1,:)-sdataDUT(2,1,:))))
title("S21"),xlabel("Frequency (Hz)"),ylabel("Absolute error (dB)")

hAx = subplot(2,2,4);hold(hAx,"on")
plot(hAx,freqFDF,db(squeeze(sdataDUT_deembed(2,2,:)-sdataDUT(2,2,:))))
title("S22"),xlabel("Frequency (Hz)"),ylabel("Absolute error (dB)")

end