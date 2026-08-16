package com.gesturemouse;

import com.gesturemouse.controller.MouseController;

public class Main {

    public static void main(String[] args) throws Exception {

        System.out.println("AI Gesture Mouse Started!");

        MouseController mouse = new MouseController();

        System.out.println("Moving mouse in 3 seconds...");

        Thread.sleep(3000);

        mouse.move(500, 300);

        System.out.println("Mouse moved successfully!");
    }
}