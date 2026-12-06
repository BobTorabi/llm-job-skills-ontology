/* ================================================================
   Database schema of the pipeline (SQL Server / T-SQL)
   Every step reads one table and writes a NEW table, so each number
   in the thesis can be traced back to a table.

   Flow:  Jobs_Work  ->  Excluded (log)  ->  Jobs_Final
          Jobs_Final ->  JobSkills (LLM extraction)  ->  SkillEscoLink (ESCO)
          JobSkills + Jobs_Final -> Onto_RoleSkill / Onto_RoleIndustrySkill
   ================================================================ */

-- 1) Raw postings as scraped (one row per scraped record, duplicates included)
CREATE TABLE dbo.Jobs_Work (
    rowKey        NVARCHAR(200) PRIMARY KEY,   -- unique key of the scraped record
    id            NVARCHAR(100),               -- posting id on the job board
    scrapeSource  VARCHAR(20),                 -- 'Indeed' | 'Glassdoor' | 'LinkedIn'
    searchKeyword NVARCHAR(100),               -- keyword used in the search, e.g. 'data engineer'
    country       NVARCHAR(50),
    title         NVARCHAR(400),
    description   NVARCHAR(MAX),               -- raw text / HTML
    companyId     BIGINT,
    companyName   NVARCHAR(300),
    companyUrl    NVARCHAR(500),
    sector        NVARCHAR(300),               -- sector label from the job board (often empty)
    experienceLevel NVARCHAR(50),              -- raw seniority label
    publishedAt   DATETIME2
);

-- 2) Removal log: rows are never deleted, only listed here with a reason
CREATE TABLE dbo.Excluded (
    rowKey NVARCHAR(200) PRIMARY KEY,          -- -> Jobs_Work.rowKey
    reason VARCHAR(40)                         -- 'short_description' | 'duplicate_id' | 'exact_text_duplicate' | 'out_of_scope_role'
);

-- 3) Final analytical table: one clean row per real job ad
CREATE TABLE dbo.Jobs_Final (
    Id               NVARCHAR(100),
    scrapeSource     VARCHAR(20),              -- jobKey = scrapeSource + '|' + Id
    country          NVARCHAR(50),             -- 'Australia' | 'Canada' | 'United Kingdom' | 'United States'
    title            NVARCHAR(400),
    descriptionClean NVARCHAR(MAX),            -- HTML removed, whitespace normalised
    role             VARCHAR(40),              -- 'Data Scientist' | 'Data Analyst' | 'Data Engineer' | 'ML Engineer' | 'Business Intelligence'
    experienceLevel  VARCHAR(10),              -- normalised: 'Entry' | 'Mid' | 'Senior' | 'Lead'
    companyName      NVARCHAR(300),
    companySector    NVARCHAR(80),             -- one of 11 sector groups, e.g. 'Financial Services & Insurance'
    publishedAt      DATETIME2,
    PRIMARY KEY (scrapeSource, Id)
);

-- 4) LLM extraction: one row per (posting, skill)
CREATE TABLE dbo.JobSkills (
    jobKey         NVARCHAR(150),              -- scrapeSource|Id  -> Jobs_Final
    skill          NVARCHAR(300),              -- name as written by the LLM
    skill_canon    NVARCHAR(300),              -- normalised canonical name
    type           VARCHAR(10),                -- 'tool' | 'hard' | 'knowledge' | 'soft'
    level          VARCHAR(12),                -- 'Basic' | 'Intermediate' | 'Advanced' | 'Expert'
    level_source   VARCHAR(10),                -- 'explicit' | 'inferred'
    requirement    VARCHAR(10),                -- 'required' | 'preferred'
    evidence_quote NVARCHAR(500),              -- verbatim span from the posting
    grounded       VARCHAR(6),                 -- 'exact' | 'fuzzy' | 'none'  (evidence check in code)
    escoUri        NVARCHAR(200),              -- filled by the ESCO linking step
    escoRelation   VARCHAR(10),                -- 'exact' | 'close' | 'broader' | 'none'
    model          VARCHAR(50),
    prompt_version VARCHAR(10)
);

-- 5) ESCO link per canonical skill (embedding retrieval + LLM re-ranking)
CREATE TABLE dbo.SkillEscoLink (
    skill_canon NVARCHAR(300) PRIMARY KEY,
    freq        INT,                           -- number of mentions
    escoUri     NVARCHAR(200),
    escoLabel   NVARCHAR(300),
    relation    VARCHAR(12),                   -- 'exact' | 'close' | 'broader' | 'none' | 'emb_strong'
    method      VARCHAR(12)                    -- 'llm' | 'embedding'
);

-- 6) Ontology edges
CREATE TABLE dbo.Onto_RoleSkill (              -- Role -REQUIRES-> Skill
    role VARCHAR(40), skill NVARCHAR(300),
    n INT, share FLOAT,                        -- postings mentioning the skill / share of the role's postings
    mean_level FLOAT, pct_required FLOAT
);
CREATE TABLE dbo.Onto_RoleIndustrySkill (      -- (Role x Industry) -REQUIRES_IN_INDUSTRY-> Skill
    role VARCHAR(40), industry NVARCHAR(80), skill NVARCHAR(300),
    n INT, share FLOAT, mean_level FLOAT, pct_required FLOAT
);
