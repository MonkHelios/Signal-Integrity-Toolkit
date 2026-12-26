function reportCausality_FD(caus,currStructure)
if (caus>80) && (caus<=100)
    disp("Causality for " + currStructure + " is good (Frequency domain check).")
elseif (caus>50) && (caus<=80)
    disp("Causality for " + currStructure + " is acceptable (Frequency domain check).")
elseif (caus>20) && (caus<=50)
    disp("Causality for " + currStructure + " is inconclusive (Frequency domain check).")
elseif (caus>=0) && (caus<=20)
    disp("Causality for " + currStructure + " is poor (Frequency domain check).")
end
end