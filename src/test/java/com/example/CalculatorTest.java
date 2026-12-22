package com.example;

import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

class CalculatorTest {
    private final Calculator calculator = new Calculator();
    @Test void addition() { assertEquals(5, calculator.add(2, 3)); }
    @Test void subtraction() { assertEquals(1, calculator.subtract(3, 2)); }
    @Test void multiplication() { assertEquals(6, calculator.multiply(2, 3)); }
    @Test void division() { assertEquals(2, calculator.divide(6, 3)); }
    @Test void divideByZero() { assertThrows(IllegalArgumentException.class, () -> calculator.divide(1, 0)); }
    @Test void absoluteNegative() { assertEquals(4, calculator.absolute(-4)); }
    @Test void absolutePositive() { assertEquals(4, calculator.absolute(4)); }
    @Test void square() { assertEquals(4, calculator.absolute(2)); }
}
