import React, { useState, useEffect } from 'react';
import { View, Text, StyleSheet, Animated } from 'react-native';
import { MaterialCommunityIcons } from '@expo/vector-icons'; // For a sleek propulsion icon

const Propulsion = () => {
    const [active, setActive] = useState(true);
    const [propulsionAnim] = useState(new Animated.Value(0)); // Animation value for propulsion level

    // Simulate propulsion status change
    useEffect(() => {
        if (active) {
            Animated.timing(propulsionAnim, {
                toValue: 100, // Full propulsion
                duration: 1000,
                useNativeDriver: false,
            }).start();
        } else {
            Animated.timing(propulsionAnim, {
                toValue: 0, // No propulsion
                duration: 1000,
                useNativeDriver: false,
            }).start();
        }
    }, [active]);

    const propulsionColor = propulsionAnim.interpolate({
        inputRange: [0, 100],
        outputRange: ['#f44336', '#4caf50'], // From red (inactive) to green (active)
    });

    return (
        <View style={styles.container}>
            <View style={styles.iconContainer}>
                <MaterialCommunityIcons
                    name="rocket-launch"
                    size={40}
                    color={active ? '#4caf50' : '#f44336'}
                />
            </View>
            <Text style={styles.label}>Propulsion:</Text>
            <Text style={[styles.value, { color: active ? '#4caf50' : '#f44336' }]}>
                {active ? 'Active' : 'Inactive'}
            </Text>

            <Animated.View
                style={[
                    styles.propulsionBar,
                    {
                        width: `${propulsionAnim}%`,
                        backgroundColor: propulsionColor,
                    },
                ]}
            />

            <Text style={styles.toggleText} onPress={() => setActive(!active)}>
                {active ? 'Turn Off' : 'Turn On'} Propulsion
            </Text>
        </View>
    );
};

const styles = StyleSheet.create({
    container: {
        marginVertical: 20,
        padding: 20,
        backgroundColor: '#1a1a1a',
        borderRadius: 12,
        alignItems: 'center',
        justifyContent: 'center',
        shadowColor: '#000',
        shadowOffset: { width: 0, height: 10 },
        shadowOpacity: 0.25,
        shadowRadius: 10,
        elevation: 5,
    },
    iconContainer: {
        marginBottom: 15,
        backgroundColor: '#333',
        padding: 10,
        borderRadius: 50,
        shadowColor: '#fff',
        shadowOffset: { width: 0, height: 0 },
        shadowOpacity: 0.7,
        shadowRadius: 5,
        elevation: 5,
    },
    label: {
        fontSize: 20,
        fontWeight: 'bold',
        color: '#fff',
        marginBottom: 10,
    },
    value: {
        fontSize: 18,
        color: '#fff',
        fontWeight: 'bold',
        marginBottom: 20,
    },
    propulsionBar: {
        height: 12,
        borderRadius: 6,
        marginBottom: 20,
    },
    toggleText: {
        fontSize: 16,
        color: '#fff',
        fontWeight: 'bold',
        textDecorationLine: 'underline',
        marginTop: 10,
    },
});

export default Propulsion;
