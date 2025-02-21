import React, { useState, useEffect } from 'react';
import { View, Text, Button, StyleSheet, ScrollView } from 'react-native';
import axios from 'axios';

const BatteryLevel = () => {
    const [batteryLevel, setBatteryLevel] = useState(50);  // Default to 50% if data isn't fetched
    const [isLoading, setIsLoading] = useState(false);

    // Fetch battery level from Flask server (if needed later)
    const fetchBatteryLevel = async () => {
        try {
            setIsLoading(true);
            const response = await axios.get('http://localhost:5000/battery');
            setBatteryLevel(response.data.battery_level || 50); // Set to 50% if data is not available
            setIsLoading(false);
        } catch (error) {
            console.error('Error fetching battery level:', error);
            setIsLoading(false);
        }
    };

    // Set new battery level (could be triggered from anywhere in the app)
    const updateBatteryLevel = (newLevel) => {
        setBatteryLevel(newLevel);  // Just update locally for now
    };

    useEffect(() => {
        fetchBatteryLevel(); // Fetch initial battery level when component mounts
    }, []);

    // Determine battery color based on level
    const getBatteryColor = () => {
        if (batteryLevel >= 75) return '#4caf50'; // Green
        if (batteryLevel >= 50) return '#ffeb3b'; // Yellow
        if (batteryLevel >= 25) return '#ff9800'; // Orange
        return '#f44336'; // Red
    };

    return (
        <ScrollView contentContainerStyle={styles.container}>
            {isLoading ? (
                <Text style={styles.loadingText}>Loading...</Text>
            ) : (
                <View style={styles.batteryContainer}>
                    <View style={[styles.batteryIcon, { borderColor: getBatteryColor() }]}>
                        <View
                            style={[
                                styles.batteryLevelFill,
                                { width: `${batteryLevel}%`, backgroundColor: getBatteryColor() },
                            ]}
                        />
                    </View>
                    <Text style={styles.batteryText}>Battery Level: {batteryLevel}%</Text>

                    <View style={styles.buttonsContainer}>
                        <Button
                            title="Increase Battery"
                            onPress={() => updateBatteryLevel(Math.min(batteryLevel + 10, 100))}
                            color="#4caf50"
                        />
                        <Button
                            title="Decrease Battery"
                            onPress={() => updateBatteryLevel(Math.max(batteryLevel - 10, 0))}
                            color="#f44336"
                        />
                    </View>
                </View>
            )}
        </ScrollView>
    );
};

const styles = StyleSheet.create({
    container: {
        flexGrow: 1,  // Ensures that the content takes all available space and scrolls when necessary
        justifyContent: 'flex-start',  // Aligns the content at the top
        alignItems: 'center',  // Centers the content horizontally
        paddingTop: 20,  // Adds some padding to the top for better spacing
        backgroundColor: '#f0f0f0',
    },
    loadingText: {
        fontSize: 18,
        fontWeight: 'bold',
        color: '#555',
    },
    batteryContainer: {
        alignItems: 'center',
        justifyContent: 'center',
        marginTop: 20,
        paddingHorizontal: 20,
    },
    batteryIcon: {
        width: 120,  // Adjust size for visibility
        height: 50,
        borderWidth: 4,
        borderRadius: 12,
        marginBottom: 10,
        position: 'relative',
        overflow: 'hidden',
        backgroundColor: '#e0e0e0',
    },
    batteryLevelFill: {
        height: '100%',
    },
    batteryText: {
        fontSize: 24,
        fontWeight: 'bold',
        marginVertical: 10,
        color: '#333',
    },
    buttonsContainer: {
        marginTop: 20,
        width: '80%',
    },
});

export default BatteryLevel;
