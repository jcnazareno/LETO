function [peak_W, energy_Wh] = leto_heater_metrics(out, heaters, end_s)
% Integrate concurrent thermostat commands as piecewise constant power.
peak_W = 0;
energy_Wh = 0;
if isempty(heaters), return; end
time = cell(size(heaters));
power = cell(size(heaters));
grid = [0;end_s];
for i = 1:numel(heaters)
    id = matlab.lang.makeValidName(heaters{i}.node);
    trace = leto_signal(out,sprintf('P_htr%d_%s',i,id));
    [time{i},idx] = unique(trace.Time(:),'last');
    power{i} = trace.Data(idx);
    assert(time{i}(1)<=1e-6 && time{i}(end)>=end_s-1e-6, ...
        'Heater trace does not cover the simulation interval.');
    grid = [grid;time{i}]; %#ok<AGROW>
end
grid = unique(grid(grid>=0 & grid<=end_s));
total = zeros(size(grid));
for i = 1:numel(heaters)
    if numel(time{i})==1
        total = total+power{i}(1);
    else
        total = total+interp1(time{i},power{i}(:),grid,'previous','extrap');
    end
end
peak_W = max(total);
energy_Wh = sum(diff(grid).*total(1:end-1))/3600;
end
