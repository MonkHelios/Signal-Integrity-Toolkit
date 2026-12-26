function reportPassivity_FD(pass,currStructure)
if (pass>99.9) && (pass<=100)
    disp("Passivity for " + currStructure + " is good (Frequency domain check).")
elseif (pass>99) && (pass<=99.9)
    disp("Passivity for " + currStructure + " is acceptable (Frequency domain check).")
elseif (pass>80) && (pass<=99)
    disp("Passivity for " + currStructure + " is inconclusive (Frequency domain check).")
elseif (pass>=0) && (pass<=80)
    disp("Passivity for " + currStructure + " is poor (Frequency domain check).")
end
end