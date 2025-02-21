import React, { useState, useEffect } from 'react';
import { View, Text, StyleSheet, Animated, Easing } from 'react-native';

const Roll = () => {
    const [roll, setRoll] = useState(10);  // Starting roll value
    const [rotation, setRotation] = useState(new Animated.Value(0)); // Animated rotation value

    // Animate the rotation whenever roll value changes
    useEffect(() => {
        Animated.timing(rotation, {
            toValue: roll,  // Rotate based on roll value
            duration: 1000,  // 1 second for the rotation animation
            easing: Easing.ease,
            useNativeDriver: true,
        }).start();
    }, [roll]);

    // Rotate the indicator to the roll value
    const rotateInterpolate = rotation.interpolate({
        inputRange: [0, 360],
        outputRange: ['0deg', '360deg'],
    });

    return (
        <View style={styles.container}>
            <Text style={styles.label}>Roll:</Text>
            <Text style={styles.value}>{roll}°</Text>

            {/* Animated Roll Indicator */}
            <View style={styles.rollIndicatorContainer}>
                <Animated.View
                    style={[
                        styles.rollIndicator,
                        {
                            transform: [{ rotate: rotateInterpolate }],
                        },
                    ]}
                />
            </View>

            {/* Increase/Decrease roll buttons */}
            <View style={styles.buttonsContainer}>
                <Text style={styles.button} onPress={() => setRoll((prev) => Math.min(prev + 10, 360))}>
                    Increase Roll
                </Text>
                <Text style={styles.button} onPress={() => setRoll((prev) => Math.max(prev - 10, 0))}>
                    Decrease Roll
                </Text>
            </View>
        </View>
    );
};

const styles = StyleSheet.create({
    container: {
        marginVertical: 10,
        padding: 15,
        backgroundColor: '#eaeaea',
        borderRadius: 12,
        alignItems: 'center',
    },
    label: {
        fontSize: 20,
        fontWeight: 'bold',
        color: '#444',
    },
    value: {
        fontSize: 18,
        marginTop: 5,
        color: '#555',
    },
    rollIndicatorContainer: {
        marginTop: 20,
        width: 100,
        height: 100,
        borderRadius: 50,
        backgroundColor: '#ccc',
        justifyContent: 'center',
        alignItems: 'center',
    },
    rollIndicator: {
        width: 60,
        height: 6,
        backgroundColor: '#4caf50',  // Green indicator
        borderRadius: 3,
        position: 'absolute',
    },
    buttonsContainer: {
        marginTop: 15,
    },
    button: {
        fontSize: 16,
        color: '#007bff',
        paddingVertical: 8,
        paddingHorizontal: 20,
        backgroundColor: '#f1f1f1',
        borderRadius: 8,
        marginVertical: 5,
        textAlign: 'center',
    },
});

export default Roll;
