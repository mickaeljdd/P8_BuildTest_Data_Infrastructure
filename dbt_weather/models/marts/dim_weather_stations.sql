{{ config(materialized='table', indexes=[{'columns': ['station_id'], 'unique': True}]) }}

select 1 as station_sk, 'ILAMAD25' as station_id, 'La Madeleine' as station_name, 'Weather Underground' as network, 50.659 as latitude, 3.070 as longitude, 23 as elevation_m, 'La Madeleine' as city, null as state, 'France' as country, 'other' as hardware, 'EasyWeatherPro_V5.1.6' as software, 1 as is_amateur
union all select 2, 'IICHTE19', 'WeerstationBS', 'Weather Underground', 51.092, 2.999, 15, 'Ichtegem', null, 'Belgium', 'other', 'EasyWeatherV1.6.6', 1
union all select 3, 'INFOCLIMAT_BERGUES', 'Bergues', 'InfoClimat', null, null, null, 'Bergues', 'Hauts-de-France', 'France', null, null, 0
union all select 4, 'INFOCLIMAT_HAZEBROUCK', 'Hazebrouck', 'InfoClimat', null, null, null, 'Hazebrouck', 'Hauts-de-France', 'France', null, null, 0
union all select 5, 'INFOCLIMAT_ARMENTIERES', 'Armentières', 'InfoClimat', null, null, null, 'Armentières', 'Hauts-de-France', 'France', null, null, 0
union all select 6, 'INFOCLIMAT_LILLE_LESQUIN', 'Lille-Lesquin', 'InfoClimat', null, null, null, 'Lille', 'Hauts-de-France', 'France', null, null, 0
