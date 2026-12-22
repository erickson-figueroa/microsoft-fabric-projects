select
    cast(hvfhs_license_num as varchar(10)) as company_key,
    cast(company_name as varchar(20))      as company_name
from {{ ref('hvfhs_companies') }}
