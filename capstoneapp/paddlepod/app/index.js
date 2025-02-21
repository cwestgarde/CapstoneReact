import {ScrollView, View, Text } from 'react-native';
import BatteryLevel from './Components/BatteryLevel';
import Throttle from './Components/Throttle';
import Speed from './Components/Speed';
import Roll from './Components/Roll';
import Mavlink from './Components/MavLink';
import Propulsion from './Components/Propulsion';

const Home = () => {
    return (
        
            <ScrollView contentContainerStyle={{ paddingBottom: 20 }}>
            <Text style={{ fontSize: 24, fontWeight: 'bold', margin: 20 }}>Dashboard</Text>
            <BatteryLevel />
            <Throttle />
            <Speed />
            <Roll />
            <Mavlink />
            <Propulsion />
         </ScrollView>

    );
};

export default Home;
