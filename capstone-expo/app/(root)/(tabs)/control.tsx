import React, { useState } from 'react';
import { ScrollView, View, Text, Button, StyleSheet } from 'react-native';
import Slider from '@react-native-community/slider';
import { MaterialCommunityIcons } from '@expo/vector-icons';
import axios from 'axios';

const ControlsTab: React.FC = () => {
    const [motorOn, setMotorOn] = useState<boolean>(false);
    const [power, setPower] = useState<number>(50);

    //ASYNCHRONOUS FUNCTION TO SEND COMMANDS TO THE FLASK SERVER
    const sendCommand = async (command: string, value?: number) => {
        try {
            await axios.post('http://192.168.1.209:5001/control', { command, value });
        } catch (error) {
            console.error('Error sending command:', error);
        }
    };

    const toggleMotor = () => {
        const newState = !motorOn;
        setMotorOn(newState);
        sendCommand(newState ? 'ON' : 'OFF');
    };

    const changePower = (newPower: number) => {
        setPower(newPower);
        sendCommand('POWER', newPower);
    };

    return (
        <ScrollView contentContainerStyle={styles.container}>
            <View style={styles.controlContainer}>
                <Text style={styles.label}>Motor Control</Text>
                <MaterialCommunityIcons name={motorOn ? 'engine' : 'engine-off'} size={50} color={motorOn ? '#4caf50' : '#f44336'} />
                <Button title={motorOn ? 'Turn Off' : 'Turn On'} onPress={toggleMotor} color={motorOn ? '#f44336' : '#4caf50'} />
            </View>
            <View style={styles.controlContainer}>
                <Text style={styles.label}>Power Level</Text>
                <Slider
                    value={power}
                    onValueChange={changePower}
                    minimumValue={0}
                    maximumValue={100}
                    step={1}
                    thumbTintColor="#4caf50"
                    minimumTrackTintColor="#4caf50"
                    maximumTrackTintColor="#fff"
                    style={styles.slider}
                />
                <Text style={styles.value}>{power}%</Text>
            </View>
        </ScrollView>
    );
};

const styles = StyleSheet.create({
    container: {
        flexGrow: 1,
        padding: 20,
        justifyContent: 'center',
        alignItems: 'center',
        backgroundColor: '#222',
    },
    controlContainer: {
        marginVertical: 20,
        padding: 20,
        backgroundColor: '#1a1a1a',
        borderRadius: 12,
        alignItems: 'center',
    },
    label: {
        fontSize: 20,
        fontWeight: 'bold',
        color: '#fff',
    },
    value: {
        fontSize: 18,
        fontWeight: 'bold',
        color: '#fff',
    },
    slider: {
        width: 250,
    },
});

export default ControlsTab;


//controls tab that can send commands to the flask server