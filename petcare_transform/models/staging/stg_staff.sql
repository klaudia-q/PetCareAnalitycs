with source as (
    select * from {{ source('petcare', 'staff') }}
),

renamed as (
    select
        id                                    as staff_id,
        first_name,
        last_name,
        first_name || ' ' || last_name        as full_name,
        lower(email)                          as email,
        pesel,
        cast(date_of_birth as date)           as date_of_birth,
        address,
        phone_number,
        role,
        salary,
        cast(hire_date as date)               as hire_date,
        cast(created_at as timestamp)         as created_at
    from source
)

select * from renamed
