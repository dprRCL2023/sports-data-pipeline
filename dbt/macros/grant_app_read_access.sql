{#- Run at the end of every dbt invocation (on-run-end hook in dbt_project.yml).
    Gives the read-only application role SELECT on marts, analyses and meta, and nothing else
    (no raw, staging or intermediate table). Does nothing when the role does not exist, so a
    plain `dbt build` on a machine without the web application is unaffected. -#}
{% macro grant_app_read_access() %}
  {% if execute %}
    {% set statement %}
      do $$
      declare s text;
      begin
        if exists (select 1 from pg_roles where rolname = 'sports_app') then
          foreach s in array array['marts', 'analyses', 'meta'] loop
            if to_regnamespace(s) is not null then
              execute format('grant usage on schema %I to sports_app', s);
              execute format('grant select on all tables in schema %I to sports_app', s);
            end if;
          end loop;
        end if;
      end $$;
    {% endset %}
    {% do run_query(statement) %}
  {% endif %}
{% endmacro %}
