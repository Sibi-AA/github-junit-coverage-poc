package com.example;

public class Calculator {
    public int add(int a, int b) { return a + b; }
    public int subtract(int a, int b) { return a - b; }
    public int multiply(int a, int b) { return a * b; }
    public int divide(int a, int b) {
        if (b == 0) { throw new IllegalArgumentException("Cannot divide by zero"); }
        return a / b;
    }
    public int absolute(int a) { return a < 0 ? -a : a; }
    public int square(int a) { return a * a; }
    public int cube(int a) { return a * a * a; }
}
