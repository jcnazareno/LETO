function out = leto_as_cell(x)
%LETO_AS_CELL Normalise a jsondecode result to a cell array of structs.
%
%   jsondecode returns a struct array when every element of a JSON array has
%   identical fields, and a cell array when they differ. The case files have
%   nodes with and without optional _source fields, so both shapes occur and
%   indexing has to work either way.

if isempty(x)
    out = {};
elseif iscell(x)
    out = x;
elseif isstruct(x)
    out = num2cell(x);
else
    out = {x};
end
end
