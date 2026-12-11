// Arduino Uno R3: встроенный светодиод на D13 (LED_BUILTIN).
// Пример bare metal: библиотека управляет оборудованием без ядра Linux.
// Это скетч Arduino, не Linux ELF; в Makefile семинара не собирается.
void setup() {                        // Выполняется один раз при старте
    pinMode(LED_BUILTIN, OUTPUT);      // Настраиваем вывод D13 на выход
}

void loop() {                         // Arduino runtime повторяет этот цикл
    digitalWrite(LED_BUILTIN, HIGH);   // Включаем встроенный светодиод
    delay(1000);                      // Ждём 1000 мс = 1 с
    digitalWrite(LED_BUILTIN, LOW);    // Выключаем светодиод
    delay(1000);                      // Ждём ещё 1 с
}
