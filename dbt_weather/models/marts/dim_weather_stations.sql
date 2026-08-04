{{ config(materialized='table', indexes=[{'columns': ['station_id'], 'unique': True}]) }}

select 1 as station_sk, 'ILAMAD25' as station_id, 'La Madeleine' as station_name, 'Weather Underground' as network, 50.659 as latitude, 3.070 as longitude, 23 as elevation_m, 'La Madeleine' as city, null as state, 'France' as country, 'other' as hardware, 'EasyWeatherPro_V5.1.6' as software, 1 as is_amateur
union all select 2, 'IICHTE19', 'WeerstationBS', 'Weather Underground', 51.092, 2.999, 15, 'Ichtegem', null, 'Belgium', 'other', 'EasyWeatherV1.6.6', 1
union all select 3, '00052', 'Armentières', 'InfoClimat', 50.689, 2.877, 16, 'Armentières', 'Hauts-de-France', 'France', 'static', null, 0
union all select 4, '000R5', 'Bergues', 'InfoClimat', 50.968, 2.441, 17, 'Bergues', 'Hauts-de-France', 'France', 'static', null, 0
union all select 5, '07015', 'Lille-Lesquin', 'InfoClimat', 50.575, 3.092, 47, 'Lille-Lesquin', 'Hauts-de-France', 'France', 'synop', null, 0
union all select 6, 'STATIC0010', 'Hazebrouck', 'InfoClimat', 50.734, 2.545, 31, 'Hazebrouck', 'Hauts-de-France', 'France', 'static', null, 0
