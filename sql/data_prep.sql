/* Data preparation in plain T-SQL (SQL Server).
   Principle: rows are never deleted. Every removal is logged in dbo.Excluded with a reason,
   so the removal funnel for the thesis is a single GROUP BY.                               */

CREATE TABLE dbo.Excluded (rowKey NVARCHAR(200) PRIMARY KEY, reason VARCHAR(40));

-- 1) Standardise categorical fields
UPDATE dbo.Jobs_Work SET
  country = CASE UPPER(LTRIM(RTRIM(country)))
              WHEN 'US' THEN 'United States' WHEN 'USA' THEN 'United States'
              WHEN 'UK' THEN 'United Kingdom' WHEN 'GB' THEN 'United Kingdom'
              WHEN 'CA' THEN 'Canada'         WHEN 'AU' THEN 'Australia'
              ELSE LTRIM(RTRIM(country)) END,
  title = LTRIM(RTRIM(title)), companyName = LTRIM(RTRIM(companyName));

-- 2) Missing or too-short descriptions
INSERT dbo.Excluded(rowKey, reason)
SELECT rowKey, 'short_description' FROM dbo.Jobs_Work
WHERE description IS NULL OR LEN(description) < 200;

-- 3) Duplicate id inside the same source: keep the longest, then the latest
WITH r AS (
  SELECT rowKey, ROW_NUMBER() OVER (PARTITION BY scrapeSource, id
                                    ORDER BY LEN(description) DESC, publishedAt DESC) rn
  FROM dbo.Jobs_Work w
  WHERE NOT EXISTS (SELECT 1 FROM dbo.Excluded e WHERE e.rowKey = w.rowKey))
INSERT dbo.Excluded(rowKey, reason) SELECT rowKey, 'duplicate_id' FROM r WHERE rn > 1;

-- 4) Same ad on several boards: identical title + description (SHA-256), any source/company
WITH r AS (
  SELECT rowKey, ROW_NUMBER() OVER (
           PARTITION BY HASHBYTES('SHA2_256', LOWER(title) + N'|' + LOWER(description))
           ORDER BY LEN(description) DESC, publishedAt DESC) rn
  FROM dbo.Jobs_Work w
  WHERE NOT EXISTS (SELECT 1 FROM dbo.Excluded e WHERE e.rowKey = w.rowKey))
INSERT dbo.Excluded(rowKey, reason) SELECT rowKey, 'exact_text_duplicate' FROM r WHERE rn > 1;

-- 5) Thesis tables
-- (a) removal funnel
SELECT ISNULL(e.reason, 'kept') AS reason, COUNT(*) AS n
FROM dbo.Jobs_Work w LEFT JOIN dbo.Excluded e ON e.rowKey = w.rowKey
GROUP BY ISNULL(e.reason, 'kept');

-- (b) removals by source: shows how much the job boards overlap
SELECT w.scrapeSource, ISNULL(e.reason, 'kept') AS reason, COUNT(*) AS n
FROM dbo.Jobs_Work w LEFT JOIN dbo.Excluded e ON e.rowKey = w.rowKey
GROUP BY w.scrapeSource, ISNULL(e.reason, 'kept') ORDER BY 1, 2;
