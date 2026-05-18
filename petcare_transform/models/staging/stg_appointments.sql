with source as (
    select * from {{ source('petcare', 'appointments') }}
),

renamed as (
    select
        id                              as appointment_id,
        service_id,
        staff_id,
        cast(date as date)              as appointment_date,
        time                            as appointment_time,
        available,
        cast(created_at as timestamp)   as created_at,
        cast(updated_at as timestamp)   as updated_at
    from source
)

select * from renamed
