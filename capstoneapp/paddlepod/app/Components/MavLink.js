import React from 'react';
import { View, Text, StyleSheet } from 'react-native';
import { MaterialCommunityIcons } from '@expo/vector-icons'; // Importing an icon library

const Mavlink = () => {
    const isConnected = true; // Simulate the Mavlink connection status
    const connectionStatus = isConnected ? "Connected" : "Not Connected";
    const statusColor = isConnected ? '#4caf50' : '#f44336'; // Green for connected, Red for not

    return (
        <View style={styles.container}>
            <Text style={styles.label}>Mavlink Status:</Text>
            <View style={styles.statusContainer}>
                <MaterialCommunityIcons
                    name={isConnected ? 'wifi' : 'wifi-off'}
                    size={40}
                    color={statusColor}
                    style={styles.icon}
                />
                <Text style={[styles.value, { color: statusColor }]}>{connectionStatus}</Text>
            </View>
        </View>
    );
};

const styles = StyleSheet.create({
    container: {
        marginVertical: 15,
        padding: 15,
        backgroundColor: '#1e1e1e', // Dark background for techy look
        borderRadius: 12,
        elevation: 5, // Adding shadow for a lifted effect
    },
    label: {
        fontSize: 20,
        fontWeight: 'bold',
        color: '#fff',
        textTransform: 'uppercase', // All caps for a technical feel
        marginBottom: 10,
    },
    statusContainer: {
        flexDirection: 'row',
        alignItems: 'center',
        justifyContent: 'center',
    },
    icon: {
        marginRight: 10,
        transform: [{ rotate: '0deg' }],
        animation: 'spin 1s linear infinite', // For spinning animation, if desired
    },
    value: {
        fontSize: 22,
        fontWeight: '600',
        letterSpacing: 1.5, // Increased letter spacing for a more techy vibe
    },
});

export default Mavlink;
