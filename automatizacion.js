import { Builder, By, until } from "selenium-webdriver";

const baseUrl = process.env.APP_URL || "http://localhost:5173";
const username = process.env.E2E_USERNAME;
const password = process.env.E2E_PASSWORD;

if (!username || !password) {
  throw new Error("Define E2E_USERNAME y E2E_PASSWORD antes de ejecutar.");
}

const docente = {
  nombre: "David",
  apellidoP: "Martínez",
  apellidoM: "Velasco",
  rfc: "aaaaa999999",
  telefono: "55123223223",
  correoPersonal: "david.martinez@ejemplo.com",
  correoInstitucional: "david@escuela.example",
};

const driver = await new Builder().forBrowser("chrome").build();

try {
  await driver.get(baseUrl);

  // Iniciar sesión
  await driver.findElement(By.id("username")).sendKeys(username);
  await driver.findElement(By.id("password")).sendKeys(password);
  await driver.findElement(
    By.xpath("//button[@type='submit' and contains(., 'Entrar al Sistema')]")
  ).click();

  await driver.wait(until.urlContains("/dashboard"), 15000);

  // Abrir Docentes y mostrar el formulario
  await driver.findElement(By.linkText("Docentes")).click();
  await driver.wait(
    until.elementLocated(
      By.xpath("//h2[normalize-space()='Docentes registrados']")
    ),
    10000
  );

  await driver.findElement(
    By.xpath("//button[contains(., 'Nuevo docente')]")
  ).click();

  await driver.findElement(By.id("docente-nombre")).sendKeys(docente.nombre);
  await driver
    .findElement(By.id("docente-apellido-p"))
    .sendKeys(docente.apellidoP);
  await driver
    .findElement(By.id("docente-apellido-m"))
    .sendKeys(docente.apellidoM);
  await driver.findElement(By.id("docente-rfc")).sendKeys(docente.rfc);
  await driver
    .findElement(By.id("docente-telefono"))
    .sendKeys(docente.telefono);
  await driver
    .findElement(By.id("docente-correo-personal"))
    .sendKeys(docente.correoPersonal);
  await driver
    .findElement(By.id("docente-correo-institucional"))
    .sendKeys(docente.correoInstitucional);

  await driver.findElement(
    By.xpath("//button[@type='submit' and contains(., 'Registrar docente')]")
  ).click();

  console.log(`Docente disponible para la prueba: ${docente.nombre}`);
} finally {
  await driver.quit();
}