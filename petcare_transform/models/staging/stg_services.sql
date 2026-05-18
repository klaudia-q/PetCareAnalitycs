with source as (
    select * from {{ source('petcare', 'services') }}
),

renamed as (
    select
        id                  as service_id,
        name                as service_name,
        category,
        price,
        duration,

        case category
            when 'Weterynarz'              then 'veterinarian'
            when 'Groomer'                 then 'groomer'
            when 'Dietetyk zwierząt'       then 'nutritionist'
            when 'Behawiorysta zwierząt'   then 'behaviorist'
            when 'Fizjoterapeuta'          then 'physiotherapist'
            else 'unknown'
        end as category_en

    from source
)

select * from renamed
