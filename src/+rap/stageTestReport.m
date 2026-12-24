function info = stageTestReport(results, suiteSize, transcript)
%STAGETESTREPORT Report every result. Empty or incomplete suites cannot pass.
info = struct();
info.transcript = string(transcript);
info.names = string({results.Name});
info.total = numel(results);
info.passed = nnz([results.Passed]);
info.failed = nnz([results.Failed]);
info.incomplete = nnz([results.Incomplete]);
info.allPassed = info.total > 0 && info.total == suiteSize && ...
    info.passed == info.total && info.failed == 0 && info.incomplete == 0;
end
