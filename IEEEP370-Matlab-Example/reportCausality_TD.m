function reportCausality_TD(caus,currStructure)
if (caus>=0) && (caus<5)
    disp("Causality for " + currStructure + " is good (Time domain check).")
elseif (caus>=5) && (caus<10)
    disp("Causality for " + currStructure + " is acceptable (Time domain check).")
elseif (caus>=10) && (caus<15)
    disp("Causality for " + currStructure + " is inconclusive (Time domain check).")
elseif (caus>=15)
    disp("Causality for " + currStructure + " is poor (Time domain check).")
end
end