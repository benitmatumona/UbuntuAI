-- UbuntuAI seed data (Member D, Day 1 Hr 3-4)
-- Sample rows for households, municipalities, and usage_readings

INSERT INTO municipalities (name, province, latitude, longitude)
VALUES
  ('City of Johannesburg', 'Gauteng', -26.2041, 28.0473),
  ('City of Tshwane', 'Gauteng', -25.7479, 28.2293);

INSERT INTO households (address, zone_name, latitude, longitude, municipality_id)
VALUES
  ('12 Vilakazi St', 'Soweto', -26.2485, 27.9012, 1),
  ('45 Empire Rd', 'Braamfontein', -26.1929, 28.0305, 1),
  ('8 Church St', 'Sunnyside', -25.7545, 28.1970, 2),
  ('21 Lynnwood Rd', 'Hatfield', -25.7480, 28.2350, 2);

INSERT INTO usage_readings (household_id, reading_type, value, unit, source, recorded_at)
SELECT
  h.id,
  reading_type,
  base_value + (day_offset * increment),
  unit,
  'seed',
  NOW() - (day_offset || ' days')::interval
FROM households h
CROSS JOIN (VALUES
  ('electricity', 12.5, 0.4, 'kWh'),
  ('water', 0.35, 0.02, 'kL')
) AS t(reading_type, base_value, increment, unit)
CROSS JOIN generate_series(0, 6) AS day_offset;