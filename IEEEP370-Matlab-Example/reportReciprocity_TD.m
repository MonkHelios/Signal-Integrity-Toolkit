function reportReciprocity_TD(reci,currStructure)
if (reci>=0) && (reci<5)
    disp("Reciprocity for " + currStructure + " is good (Time domain check).")
elseif (reci>=5) && (reci<10)
    disp("Reciprocity for " + currStructure + " is acceptable (Time domain check).")
elseif (reci>=10) && (reci<15)
    disp("Reciprocity for " + currStructure + " is inconclusive (Time domain check).")
elseif (reci>=15)
    disp("Reciprocity for " + currStructure + " is poor (Time domain check).")
end
end