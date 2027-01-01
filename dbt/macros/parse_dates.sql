{% macro parse_date(col) %}
case
    when trim({{ col }}) ~ '^\d{4}-\d{2}-\d{2}$'       then to_date(trim({{ col }}), 'YYYY-MM-DD')
    when trim({{ col }}) ~ '^\d{2}-\d{2}-\d{4}$'       then to_date(trim({{ col }}), 'DD-MM-YYYY')
    when trim({{ col }}) ~ '^\d{2}/\d{2}/\d{4}$'       then to_date(trim({{ col }}), 'DD/MM/YYYY')
    when trim({{ col }}) ~ '^\d{2} [A-Za-z]{3} \d{4}$' then to_date(trim({{ col }}), 'DD Mon YYYY')
end
{% endmacro %}


{% macro parse_timestamp(col) %}
case
    when trim({{ col }}) ~ '^\d{4}-\d{2}-\d{2} \d{2}:\d{2}$'
        then to_timestamp(trim({{ col }}), 'YYYY-MM-DD HH24:MI')::timestamp
    when trim({{ col }}) ~ '^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}$'
        then to_timestamp(trim({{ col }}), 'YYYY-MM-DD"T"HH24:MI')::timestamp
    when trim({{ col }}) ~ '^\d{2}/\d{2}/\d{4} \d{2}:\d{2}$'
        then to_timestamp(trim({{ col }}), 'DD/MM/YYYY HH24:MI')::timestamp
    when trim({{ col }}) ~ '^\d{2}-\d{2}-\d{4} \d{2}:\d{2}$'
        then to_timestamp(trim({{ col }}), 'DD-MM-YYYY HH24:MI')::timestamp
    when trim({{ col }}) ~ '^\d{2} [A-Za-z]{3} \d{4} \d{2}:\d{2} [AaPp][Mm]$'
        then to_timestamp(trim({{ col }}), 'DD Mon YYYY HH12:MI AM')::timestamp
end
{% endmacro %}