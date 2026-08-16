package com.gesturemouse.vision;

import nu.pattern.OpenCV;
import org.opencv.core.Mat;
import org.opencv.highgui.HighGui;
import org.opencv.videoio.VideoCapture;

public class WebcamTest {

    public static void main(String[] args) {

        // Load OpenCV native library
        OpenCV.loadLocally();

        VideoCapture camera = new VideoCapture(0);

        if (!camera.isOpened()) {
            System.out.println("ERROR: Could not open webcam.");
            return;
        }

        System.out.println("Webcam opened successfully!");

        Mat frame = new Mat();

        while (true) {

            if (!camera.read(frame)) {
                System.out.println("ERROR: Could not read frame.");
                break;
            }

            HighGui.imshow("AI Gesture Mouse - Webcam", frame);

            int key = HighGui.waitKey(1);

            // Press ESC to exit
            if (key == 27) {
                break;
            }
        }

        camera.release();
        HighGui.destroyAllWindows();

        System.out.println("Webcam closed.");
    }
}