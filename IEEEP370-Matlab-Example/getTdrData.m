function [zs2xAll,zfdfAll,ts2x_ns,tfdf_ns,hAll] = getTdrData

hFig2 = gcf;
hFig1 = figure(hFig2.Number - 1);

hAx2 = hFig2.CurrentAxes;
hAx1 = hFig1.CurrentAxes;

l2_s2x = findobj(hAx2,'Type','line','DisplayName','2x-Thru');
l1_s2x = findobj(hAx1,'Type','line','DisplayName','2x-Thru');

l2_fdf = findobj(hAx2,'Type','line','DisplayName','Fixture-DUT-Fixture');
l1_fdf = findobj(hAx1,'Type','line','DisplayName','Fixture-DUT-Fixture');

zs2xAll = [l1_s2x.YData.' l2_s2x.YData.'];
zfdfAll = [l1_fdf.YData.' l2_fdf.YData.'];
ts2x_ns = l1_s2x.XData.';
tfdf_ns = l1_fdf.XData.';
hAll = [hFig1 hFig2];

end