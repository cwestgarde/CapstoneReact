import { Link } from "expo-router";
import { Text, View, Pressable } from "react-native";
import { LinearGradient } from "expo-linear-gradient";

export default function Index() {
  return (
    <LinearGradient
      colors={["#4facfe", "#00f2fe"]}
      className="flex-1 justify-center items-center"
    >
      <Text className="text-xl font-semibold mb-6 text-white">Welcome to PaddlePod</Text>

      <Link href="/control" asChild>
        <Pressable className="w-64 p-4 mb-4 bg-blue-500 rounded-2xl shadow-md active:bg-blue-700">
          <Text className="text-white text-center text-lg font-medium">Controls</Text>
        </Pressable>
      </Link>

      <Link href="/maps" asChild>
        <Pressable className="w-64 p-4 mb-4 bg-green-500 rounded-2xl shadow-md active:bg-green-700">
          <Text className="text-white text-center text-lg font-medium">Tracking</Text>
        </Pressable>
      </Link>

      <Link href="/properties/1" asChild>
        <Pressable className="w-64 p-4 bg-purple-500 rounded-2xl shadow-md active:bg-purple-700">
          <Text className="text-white text-center text-lg font-medium">Properties</Text>
        </Pressable>
      </Link>
    </LinearGradient>
  );
}

// just the basic index page with links to the other pages