function reportReciprocity_FD(reci,currStructure)
if (reci>99.9) && (reci<=100)
    disp("Reciprocity for " + currStructure + " is good (Frequency domain check).")
elseif (reci>99) && (reci<=99.9)
    disp("Reciprocity for " + currStructure + " is acceptable (Frequency domain check).")
elseif (reci>80) && (reci<=99)
    disp("Reciprocity for " + currStructure + " is inconclusive (Frequency domain check).")
elseif (reci>=0) && (reci<=80)
    disp("Reciprocity for " + currStructure + " is poor (Frequency domain check).")
end
end