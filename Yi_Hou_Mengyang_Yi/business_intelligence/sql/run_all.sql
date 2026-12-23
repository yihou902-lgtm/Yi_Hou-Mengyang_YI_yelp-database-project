-- Run with the mysql client from business_intelligence/.
START TRANSACTION READ ONLY;
SOURCE sql/00_data_validation.sql
SOURCE sql/01_business_performance.sql
SOURCE sql/02_customer_satisfaction.sql
SOURCE sql/03_multidimensional_analysis.sql
SOURCE sql/04_business_quality_scoring.sql
ROLLBACK;
