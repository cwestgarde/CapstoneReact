import React, { useState, useEffect } from 'react';
import { ScrollView, View, Text, Button, StyleSheet, Animated, Easing } from 'react-native';
import { MaterialCommunityIcons } from '@expo/vector-icons';
import axios from 'axios';

const Dashboard: React.FC = () => {
    const [batteryLevel, setBatteryLevel] = useState<number>(50);
    const [isLoading, setIsLoading] = useState<boolean>(false);
    const [isConnected, setIsConnected] = useState<boolean>(true);
    const [active, setActive] = useState<boolean>(true);
    const [propulsionAnim] = useState(new Animated.Value(0));
    const [roll, setRoll] = useState<number>(10);
    const [rotation] = useState(new Animated.Value(0));
    const [speed, setSpeed] = useState<number>(0);

    useEffect(() => {
        Animated.timing(propulsionAnim, {
            toValue: active ? 100 : 0,
            duration: 1000,
            useNativeDriver: false,
        }).start();
    }, [active]);

    useEffect(() => {
        Animated.timing(rotation, {
            toValue: roll,
            duration: 1000,
            easing: Easing.ease,
            useNativeDriver: true,
        }).start();
    }, [roll]);

    const getBatteryColor = () => {
        if (batteryLevel >= 75) return '#4caf50';
        if (batteryLevel >= 50) return '#ffeb3b';
        if (batteryLevel >= 25) return '#ff9800';
        return '#f44336';
    };

    return (
        <ScrollView contentContainerStyle={styles.container}>
            <View style={styles.statusContainer}>
                <Text style={styles.label}>Mavlink Status:</Text>
                <MaterialCommunityIcons name={isConnected ? 'wifi' : 'wifi-off'} size={40} color={isConnected ? '#4caf50' : '#f44336'} />
                <Text style={[styles.value, { color: isConnected ? '#4caf50' : '#f44336' }]}>{isConnected ? 'Connected' : 'Not Connected'}</Text>
            </View>

            <View style={styles.batteryContainer}>
                <View style={[styles.batteryIcon, { borderColor: getBatteryColor() }]}>
                    <View style={[styles.batteryLevelFill, { width: `${batteryLevel}%`, backgroundColor: getBatteryColor() }]} />
                </View>
                <Text style={styles.batteryText}>Battery Level: {batteryLevel}%</Text>
            </View>

            <View style={styles.propulsionContainer}>
                <MaterialCommunityIcons name="rocket-launch" size={40} color={active ? '#4caf50' : '#f44336'} />
                <Text style={styles.label}>Propulsion:</Text>
                <Text style={[styles.value, { color: active ? '#4caf50' : '#f44336' }]}>{active ? 'Active' : 'Inactive'}</Text>
            </View>

            <View style={styles.rollContainer}>
                <Text style={styles.label}>Roll:</Text>
                <Text style={styles.value}>{roll}°</Text>
            </View>

            <View style={styles.speedContainer}>
                <Text style={styles.label}>Speed: {speed} km/h</Text>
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
    statusContainer: {
        marginVertical: 15,
        padding: 15,
        backgroundColor: '#1e1e1e',
        borderRadius: 12,
        alignItems: 'center',
    },
    batteryContainer: {
        alignItems: 'center',
        marginTop: 20,
    },
    batteryIcon: {
        width: 120,
        height: 50,
        borderWidth: 4,
        borderRadius: 12,
        overflow: 'hidden',
        backgroundColor: '#e0e0e0',
    },
    batteryLevelFill: {
        height: '100%',
    },
    propulsionContainer: {
        marginVertical: 20,
        padding: 20,
        backgroundColor: '#1a1a1a',
        borderRadius: 12,
        alignItems: 'center',
    },
    rollContainer: {
        marginVertical: 10,
        padding: 15,
        backgroundColor: '#eaeaea',
        borderRadius: 12,
        alignItems: 'center',
    },
    speedContainer: {
        alignItems: 'center',
        marginTop: 20,
    },
    label: {
        fontSize: 20,
        fontWeight: 'bold',
        color: '#fff', 
    },
    value: {
        fontSize: 18,
        fontWeight: 'bold',
    },
    batteryText: {
        fontSize: 24,
        fontWeight: 'bold',
        marginVertical: 10,
        color: '#fff',
    },
});

export default Dashboard;
