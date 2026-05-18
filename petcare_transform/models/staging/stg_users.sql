with source as (
    select * from {{ source('petcare', 'users') }}
),

renamed as (
    select
        id                                    as user_id,
        first_name,
        last_name,
        first_name || ' ' || last_name        as full_name,
        lower(email)                          as email,
        pesel,
        cast(date_of_birth as date)           as date_of_birth,
        address,
        phone_number,
        cast(created_at as timestamp)         as created_at
    from source
)

select * from renamed
