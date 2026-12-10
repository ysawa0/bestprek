# Final checks

Before delivering a draft or revision, check these five recurring misses:

1. **Report opening and clear references (#1, #16).** Read sentence 1 alone. In a report, it states where things stand now before chronology and names its subject instead of opening with a dangling reference ("the book", "this change").
   - Fails: `"The deploy failed at 08:00. We rolled back at 08:20. Service is now stable."`
   - Passes: `"Service is stable. We rolled back the failed 08:00 deploy at 08:20."`
2. **Sharp takeaway (#15).** The central takeaway stands on its own instead of getting buried in a compound sentence.
   - Fails: `"The migration is finished and every service now reads from the new database, though two services still need index tuning."`
   - Passes: `"The migration is finished. Every service now reads from the new database; two still need index tuning."`
3. **Strong endings (#10–#11).** Key sentences don't trail off on a date, condition, or qualifier.
   - Fails: `"The change could cut costs by 30% if traffic holds."`
   - Passes: `"If traffic holds, the change could cut costs by 30%."`
4. **Active verbs and net tightening (#2, #12).** Scan every sentence for unnecessary passive voice, nominalizations, and added glue phrases ("Two points apply", "Another factor matters too"). A revision should trim word count, not pad it.
   - Fails: `"A 20% reduction in cache misses yields only a 3% latency improvement, and this fix is already deployed."`
   - Passes: `"Cutting cache misses by 20% trims latency by only 3%, and production already runs this fix."`
5. **No AI tics and exact constraints (#18 + scope).** No `"not just X — it's Y"`, em-dash spam, or recap closers; requested length, headings, and verbatim quotations all hold.
