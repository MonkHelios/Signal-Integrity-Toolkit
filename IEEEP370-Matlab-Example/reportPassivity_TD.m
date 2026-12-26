function reportPassivity_TD(pass,currStructure)
if (pass>=0) && (pass<5)
    disp("Passivity for " + currStructure + " is good (Time domain check).")
elseif (pass>=5) && (pass<10)
    disp("Passivity for " + currStructure + " is acceptable (Time domain check).")
elseif (pass>=10) && (pass<15)
    disp("Passivity for " + currStructure + " is inconclusive (Time domain check).")
elseif (pass>=15)
    disp("Passivity for " + currStructure + " is poor (Time domain check).")
end
end