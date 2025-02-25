import React, { useEffect, useState } from 'react';
import MapView, { Marker } from 'react-native-maps';
import { StyleSheet, View } from 'react-native';

export default function App() {
  const [location, setLocation] = useState({
    latitude: 37.78825,  // Default latitude
    longitude: -122.4324, // Default longitude
    latitudeDelta: 0.01,
    longitudeDelta: 0.01,
  });

  useEffect(() => {
    const fetchGPS = async () => {
      try {
        const response = await fetch('http://192.168.1.209:5001/gps'); // Change to your Flask server's IP
        const data = await response.json();
        if (data.latitude && data.longitude) {
          setLocation(prev => ({
            ...prev,
            latitude: data.latitude,
            longitude: data.longitude,
          }));
        }
      } catch (error) {
        console.error('Error fetching GPS data:', error);
      }
    };

    // Fetch GPS data every 5 seconds
    const interval = setInterval(fetchGPS, 5000);

    return () => clearInterval(interval);
  }, []);

  return (
    <View style={styles.container}>
      <MapView style={styles.map} region={location}>
        <Marker coordinate={location} title="Current Location" />
      </MapView>
    </View>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
  },
  map: {
    width: '100%',
    height: '100%',
  },
});

//maps... fetches gps