function n = leto_topology_report(mdl, caseFile)
%LETO_TOPOLOGY_REPORT Count the nodes and links in a BUILT model and check them.
%
%   n = LETO_TOPOLOGY_REPORT(mdl, caseFile) counts the blocks actually present
%   in the generated model and compares them with the case file, erroring on a
%   mismatch. Run it after leto_build_model and before quoting a node count in
%   the report: the figure in section 5.3 has to come from the model that was
%   delivered, not from a count carried over from an earlier script.
%
%   Counts are taken by library reference, so they reflect the blocks Simscape
%   actually instantiated.

p = leto_block_paths();
c = jsondecode(fileread(caseFile));

n.masses      = numel(find_system(mdl, 'ReferenceBlock', p.mass));
n.conduction  = numel(find_system(mdl, 'ReferenceBlock', p.conduction));
n.radiation   = numel(find_system(mdl, 'ReferenceBlock', p.radiation));
n.heatSources = numel(find_system(mdl, 'ReferenceBlock', p.heatSource));
n.tempSources = numel(find_system(mdl, 'ReferenceBlock', p.tempSource));

nodes = leto_as_cell(c.nodes);
isBoundary = cellfun(@(x) isfield(x, 'T_fixed_K'), nodes);
n.expectedMasses = sum(~isBoundary);
n.expectedLinks  = numel(leto_as_cell(c.conductive_links));
n.expectedHeads  = sum(cellfun(@(x) contains(x.id, 'terma_t1_head'), nodes));

fprintf('\n%s topology, as built:\n', mdl);
fprintf('  thermal mass nodes      %d   (case file: %d)\n', n.masses, n.expectedMasses);
fprintf('  conductive links        %d   (case file: %d)\n', n.conduction, n.expectedLinks);
fprintf('  radiative surfaces      %d\n', n.radiation);
fprintf('  heat flow sources       %d\n', n.heatSources);
fprintf('  temperature sources     %d\n', n.tempSources);
fprintf('  Terma T1 head nodes     %d\n', n.expectedHeads);

if n.masses ~= n.expectedMasses || n.conduction ~= n.expectedLinks
    error('leto:topologyMismatch', ...
          ['Built model does not match %s: %d mass nodes vs %d, %d links vs %d. ' ...
           'Do not quote these counts in the report until they agree.'], ...
          caseFile, n.masses, n.expectedMasses, n.conduction, n.expectedLinks);
end
fprintf('  topology matches the case file.\n');
end
