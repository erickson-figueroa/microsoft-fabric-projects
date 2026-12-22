{#-
  Small helpers that read the same in every model and compile to the right SQL for each engine:
  T-SQL on the Fabric Warehouse, DuckDB in the pull request checks.
-#}

{% macro hour_of(col) %}{{ return(adapter.dispatch('hour_of')(col)) }}{% endmacro %}
{% macro fabric__hour_of(col) %}datepart(hour, {{ col }}){% endmacro %}
{% macro default__hour_of(col) %}extract(hour from {{ col }}){% endmacro %}

{% macro day_name(col) %}{{ return(adapter.dispatch('day_name')(col)) }}{% endmacro %}
{% macro fabric__day_name(col) %}datename(weekday, {{ col }}){% endmacro %}
{% macro default__day_name(col) %}dayname({{ col }}){% endmacro %}

{# ISO day of week: Monday = 1 ... Sunday = 7 #}
{% macro iso_weekday(col) %}{{ return(adapter.dispatch('iso_weekday')(col)) }}{% endmacro %}
{# 1900-01-01 was a Monday, so counting days from it gives the weekday without any server setting #}
{% macro fabric__iso_weekday(col) %}(datediff(day, cast('1900-01-01' as date), {{ col }}) % 7 + 1){% endmacro %}
{% macro default__iso_weekday(col) %}isodow({{ col }}){% endmacro %}

{% macro month_name(col) %}{{ return(adapter.dispatch('month_name')(col)) }}{% endmacro %}
{% macro fabric__month_name(col) %}datename(month, {{ col }}){% endmacro %}
{% macro default__month_name(col) %}monthname({{ col }}){% endmacro %}

{% macro safe_divide(numerator, denominator) -%}
    ({{ numerator }}) * 1.0 / nullif({{ denominator }}, 0)
{%- endmacro %}
