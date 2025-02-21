import React, { useState, useEffect } from 'react';
import { View, Text, Button, StyleSheet } from 'react-native';
import axios from 'axios';

const Speed = () => {
    const [speed, setSpeed] = useState(0);

    // Fetch speed from Flask server
    const fetchSpeed = async () => {
        try {
            const response = await axios.get('http://localhost:5000/speed');
            setSpeed(response.data.speed);  // Assuming the API returns the speed value
        } catch (error) {
            console.error('Error fetching speed:', error);
        }
    };

    // Set new speed 
    const updateSpeed = async (newSpeed) => {
        try {
            await axios.post('http://localhost:5000/speed', { speed: newSpeed });
            fetchSpeed(); // Fetch updated speed
        } catch (error) {
            console.error('Error updating speed:', error);
        }
    };

    useEffect(() => {
        fetchSpeed(); // Fetch initial speed when component mounts
    }, []);

    // Determine the speed bar color based on the speed
    const getSpeedColor = () => {
        if (speed >= 75) return '#4caf50'; // Green for high
        if (speed >= 50) return '#ffeb3b'; // Yellow for medium
        if (speed >= 25) return '#ff9800'; // Orange for low
        return '#f44336'; // Red for very low
    };

    return (
        <View style={styles.container}>
            <View style={styles.speedContainer}>
                <Text style={styles.speedText}>Speed: {speed} km/h</Text>
                <View style={[styles.speedBar, { width: `${speed}%`, backgroundColor: getSpeedColor() }]} />
            </View>
            <View style={styles.buttonsContainer}>
                <Button
                    title="Increase Speed"
                    onPress={() => updateSpeed(speed + 10)}  // Increase speed by 10 km/h
                    color="#4caf50"
                />
                <Button
                    title="Decrease Speed"
                    onPress={() => updateSpeed(speed - 10)}  // Decrease speed by 10 km/h
                    color="#f44336"
                />
            </View>
        </View>
    );
};

const styles = StyleSheet.create({
    container: {
        flex: 1,
        justifyContent: 'center',
        alignItems: 'center',
        padding: 20,
        backgroundColor: '#f0f0f0',
    },
    speedContainer: {
        alignItems: 'center',
        justifyContent: 'center',
        marginBottom: 20,
    },
    speedText: {
        fontSize: 24,
        fontWeight: 'bold',
        marginBottom: 10,
    },
    speedBar: {
        width: '80%',
        height: 20,
        borderRadius: 5,
        marginVertical: 10,
    },
    buttonsContainer: {
        width: '80%',
    },
});

export default Speed;
