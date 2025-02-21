import { Stack } from 'expo-router';
import { View, Text, StyleSheet } from 'react-native';

const Layout = () => {
    return (
        <Stack>
            <View style={styles.headerContainer}>
                <Text style={styles.headerText}>Dashboard</Text>
            </View>
        </Stack>
    );
};

const styles = StyleSheet.create({
    scrollContainer: {
        flexGrow: 1,  // Ensures scrolling when content exceeds screen size
        backgroundColor: '#f0f0f0',
      },
      container: {
        alignItems: 'center',
        paddingTop: 20,
      },
});

export default Layout;
