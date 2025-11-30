from  gpiozero import Button, LED, AngularServo, DigitalOutputDevice
from time import sleep
from signal import pause
from roboflow import Roboflow

### Edit these numbers to tweak the rotation of the motors and the pins of the input/output and other things, I hope I've made the variable names intuitive enough

# Pin out
buttonPin = 4
entranceServoPin = 5
separatorServoPin = 6
ledGreenPin = 7
ledRedPin = 8
pumpPin = 9


# Servo variables
servoMinAngle = 0
servoMaxAngle = 180
openAngle = 120
closeAngle = 0
bottleAngle = 80
canAngle = 160

# Miscellaneous
pumpSleepTime = 5 # How long to keep the pump on, essentially how much water it dispenses
flashSpeed = 2 # How fast the red led flashes
acceptDelay = 5 # How long to keep the entrance servo open

# Setting the pin outs of the devices, as well as passing arguments like angles for the servo motors
ledGreen = LED(ledGreenPin)
ledRed = LED(ledRedPin)
button = Button(buttonPin)
pump = DigitalOutputDevice(pumpPin)
entranceServo = AngularServo(entranceServoPin, min_angle=servoMinAngle, max_angle=servoMaxAngle, initial_angle=closeAngle)
separatorServo = AngularServo(separatorServoPin, min_angle=servoMinAngle, max_angle=servoMaxAngle, initial_angle=closeAngle)
 
#Importing the object detection model
canBottleAPI = None
modelName = None
rf = Roboflow(api_key=canBottleAPI)
project = rf.workspace().project(modelName)
model = project.version(1).model

#Initialize
entranceServo.angle = closeAngle
ledGreen.off()
ledRed.off()
pump.off()
# camera.on() idk what camera you guys are using so i can't code this part yet

def deny():
    entranceServo.angle = closeAngle
    ledRed.on()
    sleep(5)
    ledRed.off()
    return

def dispense():
    pump.on()
    sleep(pumpSleepTime)
    pump.off()
    return

def accept(materialType):
    ledGreen.on()
    entranceServo.angle = openAngle
    sleep(acceptDelay)
    entranceServo.angle = closeAngle

    if materialType == "bottle":
        separatorServo.angle = bottleAngle
    elif materialType == "can":
        separatorServo.angle = canAngle

    dispense()
    return

def checkObject():
    insertedObject = None
    material = model.predict(insertedObject, confidence=50, overlap=30).json()

    if material == "bottle":
        accept("bottle")
        return
    elif material == "can":
        accept("can")
        return

    deny()
    return

if __name__ == "__main__":
    
    button.when_pressed = checkObject
    
    pause()