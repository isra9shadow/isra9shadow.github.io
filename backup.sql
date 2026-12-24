-- Copia completa de la base de datos de producción.
-- Este sitio son ficheros estáticos, así que la base de datos es esta. Entera.

CREATE TABLE gatos (
  nombre   VARCHAR(20) PRIMARY KEY,
  cargo    VARCHAR(80) NOT NULL,
  password VARCHAR(80) NOT NULL -- sí, en claro; los gatos no aceptan políticas
);

INSERT INTO gatos VALUES
  ('Mei',  'Revisión de código, sentada encima', 'miau'),
  ('Taro', 'Seguridad física del servidor',      'miau');

-- Por si venías a esto: DROP TABLE gatos;
-- ERROR 1451: no se puede borrar un gato que está dormido encima del teclado.
