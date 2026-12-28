# Week 07: My City Report

## Configuration
- My mobile number last digit: 9
- Intentionally omitted city: Rajshahi

## Decision: Stop with a clear message

I chose to stop the pipeline when the same city has different managers. This prevents incorrect revenue attribution and avoids silently assigning orders to the wrong manager. The pipeline checks for conflicting managers before merging. One downside is that the report cannot be generated until the conflicting city records are manually corrected.

## AI Usage Note

I used AI to understand pandas operations, debug merge issues, and plan the experiments. I corrected the experiment code to use the correct delivered orders and verified the actual outputs. I learned how duplicate keys can increase rows and revenue during a merge. I still need more practice with data validation and ETL pipeline design.