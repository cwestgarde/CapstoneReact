import React, { useState, useEffect } from 'react';
import { View, Text, Button, StyleSheet, ScrollView } from 'react-native';
import axios from 'axios';

const Throttle = () => {
    const [throttleLevel, setThrottleLevel] = useState(50);  // Default throttle level at 50%
    const [isLoading, setIsLoading] = useState(false);

    // Fetch throttle level from Flask server
    const fetchThrottleLevel = async () => {
        try {
            setIsLoading(true);
            const response = await axios.get('http://localhost:5000/throttle');
            setThrottleLevel(response.data.throttle_level || 50); // Default to 50 if no data
            setIsLoading(false);
        } catch (error) {
            console.error('Error fetching throttle level:', error);
            setIsLoading(false);
        }
    };

    // Set new throttle level (this could be triggered from anywhere in the app)
    const updateThrottleLevel = (newLevel) => {
        setThrottleLevel(newLevel);  // Just update locally for now
    };

    useEffect(() => {
        fetchThrottleLevel(); // Fetch throttle level when component mounts
    }, []);

    // Style for the throttle bar
    const getThrottleColor = () => {
        if (throttleLevel >= 75) return '#4caf50';  // Green for high throttle
        if (throttleLevel >= 50) return '#ffeb3b';  // Yellow for medium
        if (throttleLevel >= 25) return '#ff9800';  // Orange for low throttle
        return '#f44336';  // Red for very low throttle
    };

    return (
        <ScrollView contentContainerStyle={styles.container}>
            {isLoading ? (
                <Text style={styles.loadingText}>Loading...</Text>
            ) : (
                <View style={styles.throttleContainer}>
                    <View style={styles.throttleBarContainer}>
                        <View
                            style={[
                                styles.throttleBarFill,
                                {
                                    width: `${throttleLevel}%`,
                                    backgroundColor: getThrottleColor(),
                                },
                            ]}
                        />
                    </View>
                    <Text style={styles.throttleText}>
                        Throttle Level: {throttleLevel}%
                    </Text>

                    <View style={styles.buttonsContainer}>
                        <Button
                            title="Increase Throttle"
                            onPress={() => updateThrottleLevel(Math.min(throttleLevel + 10, 100))}
                            color="#4caf50"
                        />
                        <Button
                            title="Decrease Throttle"
                            onPress={() => updateThrottleLevel(Math.max(throttleLevel - 10, 0))}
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
        flexGrow: 1,  // Ensures scrolling when the content exceeds the screen size
        justifyContent: 'flex-start',  // Aligns content at the top of the screen
        alignItems: 'center',
        paddingTop: 20,
        backgroundColor: '#f0f0f0',
    },
    loadingText: {
        fontSize: 18,
        fontWeight: 'bold',
        color: '#555',
    },
    throttleContainer: {
        alignItems: 'center',
        justifyContent: 'center',
        marginTop: 40,  // Adds space between the components
        paddingHorizontal: 20,
    },
    throttleBarContainer: {
        width: '80%',
        height: 30,
        borderRadius: 15,
        backgroundColor: '#e0e0e0',
        overflow: 'hidden',
        marginBottom: 20,
    },
    throttleBarFill: {
        height: '100%',
        borderRadius: 15,
    },
    throttleText: {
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

export default Throttle;
