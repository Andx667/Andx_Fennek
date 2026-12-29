//! Remote functions for tools/workbench.py. Only compiled in Workbench, never part of the game.
class Andx_FennekToolRequest : JsonApiStruct
{
	string Cmd;
	string Arg;

	void Andx_FennekToolRequest()
	{
		RegV("Cmd");
		RegV("Arg");
	}
}

class Andx_FennekToolResponse : JsonApiStruct
{
	string Result;

	void Andx_FennekToolResponse()
	{
		RegV("Result");
	}
}

class Andx_FennekTool : NetApiHandler
{
	override JsonApiStruct GetRequest()
	{
		return new Andx_FennekToolRequest();
	}

	override JsonApiStruct GetResponse(JsonApiStruct request)
	{
		Andx_FennekToolRequest req = Andx_FennekToolRequest.Cast(request);
		Andx_FennekToolResponse response = new Andx_FennekToolResponse();
		response.Result = Run(req.Cmd, req.Arg);
		return response;
	}

	protected string Run(string cmd, string arg)
	{
		if (cmd == "register")
		{
			ResourceManager rm = Workbench.GetModule(ResourceManager);
			if (!rm)
				return "no resource manager";
			if (rm.RegisterResourceFile(arg, true))
				return "ok";
			return "failed";
		}
		if (cmd == "rebuild")
		{
			ResourceManager rm = Workbench.GetModule(ResourceManager);
			if (!rm)
				return "no resource manager";
			array<string> files = {};
			arg.Split("|", files, true);
			rm.RebuildResourceFiles(files, "PC");
			return "ok";
		}
		if (cmd == "find")
			return Find(arg);
		if (cmd == "cat")
			return Cat(arg);
		if (cmd == "size")
			return TextureSize(arg);
		if (cmd == "gm")
			return GameMaster(arg);
		if (cmd == "open")
		{
			Workbench.OpenModule(WorldEditor);
			WorldEditor editor = Workbench.GetModule(WorldEditor);
			return editor.SetOpenedResource(arg).ToString();
		}
		if (cmd == "play" || cmd == "stop")
		{
			// leave nothing running or alive while the editor closes the game world
			if (GetGame() && GetGame().GetCallqueue())
			{
				GetGame().GetCallqueue().Remove(DriveStep);
				GetGame().GetCallqueue().Remove(CameraStep);
				GetGame().GetCallqueue().Remove(PressStep);
				GetGame().GetCallqueue().Remove(ConvoyStep);
				GetGame().GetCallqueue().Remove(WatchStep);
				GetGame().GetCallqueue().Remove(MastStep);
				s_aConvoy.Clear();
				s_mPressed.Clear();
			}
			if (s_Vehicle)
				SCR_EntityHelper.DeleteEntityAndChildren(s_Vehicle);
			s_Vehicle = null;
			s_User = null;
			if (s_Other)
				SCR_EntityHelper.DeleteEntityAndChildren(s_Other);
			s_Other = null;
			s_bDriving = false;
			s_aCamera = null;
			WorldEditor editor = Workbench.GetModule(WorldEditor);
			if (cmd == "play")
				editor.SwitchToGameMode();
			else
				editor.SwitchToEditMode();
			return "ok";
		}
		if (cmd == "fps")
			return System.GetFPS().ToString();
		if (cmd == "clear") // everything this tool has spawned with "keep"
		{
			foreach (IEntity spawned : s_aSpawned)
			{
				if (spawned)
					SCR_EntityHelper.DeleteEntityAndChildren(spawned);
			}
			s_aSpawned.Clear();
			return "ok";
		}
		if (cmd == "spawn")
			return Spawn(arg);
		if (cmd == "place")
			return Place(arg);
		if (cmd == "pick")
			return Pick(arg);
		if (cmd == "report")
			return Report();
		if (cmd == "road")
			return NearestRoad(arg);
		if (cmd == "drive")
			return Drive(arg);
		if (cmd == "signal")
			return Signal(arg);
		if (cmd == "console")
		{
			// zoom, field of view and range the console shows
			Andx_FennekSightComponent used = Andx_FennekSightComponent.FindUsed(SCR_PlayerController.GetLocalControlledEntity());
			if (!used)
				return "no sight";
			return used.GetCameraName() + " zoom " + used.GetSelectedZoom() + " fov " + used.GetPictureFov() + " range " + used.GetSelectedRange() + " info " + used.GetFOVInfo();
		}
		if (cmd == "mast")
			return Mast(arg);
		if (cmd == "fill")
			return Fill();
		if (cmd == "crew")
			return Crew(arg);
		if (cmd == "user")
			return User(arg);
		if (cmd == "seat")
			return Seat(arg);
		if (cmd == "lights")
			return Lights(arg);
		if (cmd == "health")
			return Health(arg);
		if (cmd == "look")
			return Look();
		if (cmd == "time")
		{
			ChimeraWorld world = ChimeraWorld.CastFrom(GetGame().GetWorld());
			TimeAndWeatherManagerEntity manager = world.GetTimeAndWeatherManager();
			if (!manager)
				return "no weather manager in this world";
			manager.SetTimeOfTheDay(arg.ToFloat(), true);
			return "time " + manager.GetTimeOfTheDay();
		}
		if (cmd == "weather")
		{
			// "Clear", "Cloudy", "Overcast", "Rainy": the same light for every picture
			ChimeraWorld weatherWorld = ChimeraWorld.CastFrom(GetGame().GetWorld());
			TimeAndWeatherManagerEntity weather = weatherWorld.GetTimeAndWeatherManager();
			if (!weather)
				return "no weather manager in this world";
			weather.ForceWeatherTo(true, arg);
			return "weather " + weather.GetCurrentWeatherState().GetStateName();
		}
		if (cmd == "speed")
		{
			// forward speed in km/h, to check the top speed in a small world
			if (!s_Vehicle)
				return "spawn first";
			s_Vehicle.GetPhysics().SetVelocity(s_Vehicle.VectorToParent(Vector(0, 0, arg.ToFloat() / 3.6)));
			return "ok";
		}
		if (cmd == "other")
			return Other(arg);
		if (cmd == "convoy")
			return Convoy(arg);
		if (cmd == "reports")
			return Reports();
		if (cmd == "press")
			return Press(arg);
		if (cmd == "me")
			return Me();
		if (cmd == "gun")
			return Gun(arg);
		if (cmd == "ctx")
			return Aim(arg);
		if (cmd == "tape")
		{
			// 0 or 1: tape on the number plates
			Andx_FennekMarkingsComponent markings = Andx_FennekMarkingsComponent.Cast(s_Vehicle.FindComponent(Andx_FennekMarkingsComponent));
			markings.SetPlateTaped(arg == "1");
			return "taped " + markings.IsPlateTaped();
		}
		if (cmd == "save")
		{
			// writes the vehicle as a saved game does and removes it. Needs a world with SCR_PersistenceSystem
			PersistenceSystem persistence = PersistenceSystem.GetInstance();
			if (!persistence || !s_Vehicle)
				return "no saved games in this world, or no vehicle";
			bool saved = persistence.Save(s_Vehicle);
			s_SavedId = persistence.GetId(s_Vehicle);
			persistence.StopTracking(s_Vehicle, false);
			SCR_EntityHelper.DeleteEntityAndChildren(s_Vehicle);
			return "saved " + saved;
		}
		if (cmd == "load")
		{
			// brings the vehicle of "save" back
			PersistenceSpawnRequest request = new PersistenceSpawnRequest();
			request.Include = {s_SavedId};
			request.Collection = PersistenceSystem.GetInstance().FindCollection("Vehicle");
			s_Loaded = new PersistenceResultCallback(OnLoaded);
			PersistenceSystem.GetInstance().RequestSpawn(request, s_Loaded);
			return "ok";
		}
		if (cmd == "options")
		{
			// "night rangefinder", each 0 or 1
			Andx_FennekOptionsComponent options = Andx_FennekOptionsComponent.Cast(s_Vehicle.FindComponent(Andx_FennekOptionsComponent));
			array<string> values = {};
			arg.Split(" ", values, true);
			if (values.Count() > 1)
				options.SetOptions(values[0] == "1", values[1] == "1");
			return "night " + options.HasNightVision() + " rangefinder " + options.HasRangefinder1530();
		}
		if (cmd == "thermal")
		{
			// material of the thermal effect for the current camera, or nothing to switch it off
			BaseWorld thermalWorld = GetGame().GetWorld();
			thermalWorld.SetCameraPostProcessEffect(thermalWorld.GetCurrentCameraId(), 11, PostProcessEffectType.ThermalImaging, arg);
			return "ok";
		}
		if (cmd == "widgets")
			return Widgets(GetGame().GetWorkspace().FindAnyWidget(arg), "");
		if (cmd == "mirrors")
			return Mirrors();
		if (cmd == "dampening")
		{
			// how much the seat of the player muffles sounds from outside
			const string variables = "{A60F08955792B575}Sounds/_SharedData/Variables/GlobalVariables.conf";
			return "coverage " + AudioSystem.GetVariableValue("GCurrVehicleCoverage", variables) + " interior " + AudioSystem.GetVariableValue("GVehicleInterior", variables);
		}
		if (cmd == "watch")
			return Watch(arg);
		if (cmd == "connect")
			return Connect(arg);
		if (cmd == "bones")
			return Bones(arg);
		if (cmd == "freelook")
			return FreeLook(arg);
		if (cmd == "actions")
			return Actions(-1);
		if (cmd == "act")
			return Actions(arg.ToInt());
		if (cmd == "cam")
			return Camera(arg);
		if (cmd == "trace")
			return Trace(arg);
		if (cmd == "shoot")
			return Shoot(arg);
		if (cmd == "fuel")
			return Fuel();
		if (cmd == "shot")
			return System.MakeScreenshot("$profile:" + arg).ToString();
		return "unknown command " + cmd;
	}

	protected ref array<string> m_aFound;

	//! "ext word word": resources with this extension whose path contains every word
	protected string Find(string arg)
	{
		array<string> words = {};
		arg.Split(" ", words, true);
		SearchResourcesFilter filter = new SearchResourcesFilter();
		filter.fileExtensions = {words[0]};
		words.RemoveOrdered(0);
		filter.searchStr = words;
		m_aFound = {};
		ResourceDatabase.SearchResources(filter, OnFound);
		string text;
		foreach (string path : m_aFound)
			text += path + "\n";
		return text;
	}

	protected void OnFound(ResourceName name, string exactPath = "")
	{
		m_aFound.Insert(name);
	}

	//! Copies a text resource of the game into the profile folder, so that it can be read outside
	protected string Cat(string path)
	{
		FileHandle source = FileIO.OpenFile(path, FileMode.READ);
		if (!source)
			return "cannot open";
		FileHandle target = FileIO.OpenFile("$profile:cat.txt", FileMode.WRITE);
		string line;
		int count;
		while (source.ReadLine(line) >= 0)
		{
			target.WriteLine(line);
			count++;
		}
		source.Close();
		target.Close();
		return count.ToString() + " lines";
	}

	//! Width and height from the header of a texture (.edds)
	protected string TextureSize(string path)
	{
		FileHandle file = FileIO.OpenFile(path, FileMode.READ);
		if (!file)
			return "cannot open";
		int value, width, height;
		file.Read(value, 4);
		file.Read(value, 4);
		file.Read(value, 4);
		file.Read(height, 4);
		file.Read(width, 4);
		file.Close();
		return width.ToString() + " x " + height.ToString();
	}

	//! "close" closes the Game Master; other text opens it and lists the vehicles it offers whose path contains the text
	protected string GameMaster(string part)
	{
		SCR_EditorManagerEntity manager = SCR_EditorManagerEntity.GetInstance();
		if (!manager)
			return "no editor manager";
		if (part == "close")
		{
			manager.Close();
			return "opened " + manager.IsOpened() + " camera " + GetGame().GetCameraManager().CurrentCamera();
		}
		if (!manager.IsOpened())
			manager.Open();
		SCR_PlacingEditorComponentClass data = SCR_PlacingEditorComponentClass.Cast(SCR_PlacingEditorComponentClass.GetInstance(SCR_PlacingEditorComponent, true));
		if (!data)
			return "no placing component yet";
		array<ResourceName> prefabs = {};
		data.GetPrefabs(prefabs, true);
		SCR_ContentBrowserEditorComponent browser = SCR_ContentBrowserEditorComponent.Cast(SCR_ContentBrowserEditorComponent.GetInstance(SCR_ContentBrowserEditorComponent, true));
		string text = "offers " + prefabs.Count().ToString();
		foreach (ResourceName prefab : prefabs)
		{
			if (prefab.Contains(part))
			{
				int id = data.GetPrefabID(prefab);
				text += "\n" + id.ToString() + " " + prefab;
				if (browser && browser.GetInfo(id))
				{
					SCR_EditableEntityUIInfo info = browser.GetInfo(id);
					array<EEditableEntityLabel> labels = {};
					info.GetEntityLabels(labels);
					text += " '" + info.GetName() + "' faction " + info.GetFactionKey() + " picture " + info.GetImage() + " available " + browser.IsPrefabIDAvailable(id).ToString() + " labels";
					foreach (EEditableEntityLabel label : labels)
					{
						text += " " + typename.EnumToString(EEditableEntityLabel, label);
					}
				}
				else
				{
					text += " no info";
				}
			}
		}
		if (browser && !part.IsEmpty())
		{
			// show modded vehicles in the bar at the bottom (the text search only knows names from string tables)
			browser.ResetAllLabels();
			browser.SetLabel(EEditableEntityLabel.ENTITYTYPE_VEHICLE, true);
			browser.SetLabel(EEditableEntityLabel.CONTENT_MODDED, true);
			browser.FilterEntries();
			text += "\nmodded vehicles in the menu " + browser.GetFilteredPrefabCount().ToString();
		}
		return text;
	}

	protected static IEntity s_Vehicle;
	protected static ref array<IEntity> s_aSpawned = {};

	//! "prefab x z [yaw] [keep]": keep leaves the vehicle before it, for measuring with several
	protected string Spawn(string arg)
	{
		array<string> words = {};
		arg.Split(" ", words, true);
		BaseWorld world = GetGame().GetWorld();
		if (!world)
			return "no world";
		// a vehicle spawned into a world that still loads never starts its scripts
		if (!GetGame().InPlayMode())
			return "not playing yet";
		Resource resource = Resource.Load(words[0]);
		if (!resource.IsValid())
			return "prefab not found";
		if (s_Other)
			SCR_EntityHelper.DeleteEntityAndChildren(s_Other);
		if (s_Vehicle && words.Count() < 5)
			SCR_EntityHelper.DeleteEntityAndChildren(s_Vehicle);
		EntitySpawnParams params = new EntitySpawnParams();
		params.TransformMode = ETransformMode.WORLD;
		vector position = Vector(words[1].ToFloat(), 0, words[2].ToFloat());
		position[1] = world.GetSurfaceY(position[0], position[2]) + 0.3;
		if (words.Count() > 3)
			Math3D.AnglesToMatrix(Vector(words[3].ToFloat(), 0, 0), params.Transform);
		params.Transform[3] = position;
		s_Vehicle = GetGame().SpawnEntityPrefab(resource, world, params);
		if (!s_Vehicle)
			return "not spawned";
		if (words.Count() > 4)
			s_aSpawned.Insert(s_Vehicle);
		return "spawned at " + position.ToString();
	}

	//! "prefab x z" while editing: a vehicle that belongs to the world, as in a mission. Never save the world afterwards.
	protected string Place(string arg)
	{
		if (GetGame().InPlayMode())
			return "stop first";
		array<string> words = {};
		arg.Split(" ", words, true);
		WorldEditor editor = Workbench.GetModule(WorldEditor);
		WorldEditorAPI api = editor.GetApi();
		if (!api || !api.GetWorld())
			return "no world";
		vector position = Vector(words[1].ToFloat(), 0, words[2].ToFloat());
		position[1] = api.GetTerrainSurfaceY(position[0], position[2]) + 0.3;
		api.BeginEntityAction("Fennek test");
		IEntitySource source = api.CreateEntity(words[0], "", api.GetCurrentEntityLayerId(), null, position, vector.Zero);
		api.EndEntityAction();
		return "placed " + (source != null) + " at " + position;
	}

	//! "x z" in the game: takes the vehicle that stands there for the other commands
	protected string Pick(string arg)
	{
		array<string> words = {};
		arg.Split(" ", words, true);
		BaseWorld world = GetGame().GetWorld();
		if (!world)
			return "no world";
		s_aNear = {};
		world.QueryEntitiesBySphere(Vector(words[0].ToFloat(), world.GetSurfaceY(words[0].ToFloat(), words[1].ToFloat()), words[1].ToFloat()), 15, AddNear);
		foreach (IEntity entity : s_aNear)
		{
			if (!Vehicle.Cast(entity))
				continue;
			s_Vehicle = entity;
			return "picked " + entity.GetPrefabData().GetPrefabName();
		}
		return "none";
	}

	//! "x z": the closest road with its points
	protected string NearestRoad(string arg)
	{
		array<string> words = {};
		arg.Split(" ", words, true);
		SCR_AIWorld aiWorld = SCR_AIWorld.Cast(GetGame().GetAIWorld());
		if (!aiWorld || !aiWorld.GetRoadNetworkManager())
			return "no road network";
		BaseRoad road;
		float distance;
		aiWorld.GetRoadNetworkManager().GetClosestRoad(Vector(words[0].ToFloat(), 0, words[1].ToFloat()), road, distance);
		if (!road)
			return "none";
		array<vector> points = {};
		road.GetPoints(points);
		string text = "width " + road.GetWidth() + " distance " + distance;
		foreach (vector point : points)
			text += " | " + point[0] + " " + point[1] + " " + point[2];
		return text;
	}

	protected static bool s_bAuto;
	protected static bool s_bDriving;
	protected static int s_iGear;
	protected static float s_fThrottle, s_fSteering, s_fBrake, s_fShift;

	//! "gear throttle steering brake": test driver with automatic clutch; gear "a" shifts by itself
	//! (0 reverse, 1 neutral, 2 first gear)
	protected string Drive(string arg)
	{
		array<string> words = {};
		arg.Split(" ", words, true);
		if (!s_Vehicle || words.Count() < 4)
			return "no vehicle or too few values";
		VehicleWheeledSimulation simulation = VehicleWheeledSimulation.Cast(s_Vehicle.FindComponent(VehicleWheeledSimulation));
		if (!simulation || !simulation.IsValid())
			return "no simulation";
		Physics physics = s_Vehicle.GetPhysics();
		if (physics)
			physics.SetActive(ActiveState.ALWAYS_ACTIVE);
		CarControllerComponent controller = CarControllerComponent.Cast(s_Vehicle.FindComponent(CarControllerComponent));
		if (controller)
			controller.SetPersistentHandBrake(false);
		s_bAuto = words[0] == "a";
		if (s_bAuto)
			s_iGear = Math.Max(simulation.GetGear(), 2);
		else
			s_iGear = words[0].ToInt();
		s_fThrottle = words[1].ToFloat();
		s_fSteering = words[2].ToFloat();
		s_fBrake = words[3].ToFloat();
		if (!s_bDriving)
			GetGame().GetCallqueue().CallLater(DriveStep, 0, true);
		s_bDriving = true;
		return "ok";
	}

	protected static void DriveStep()
	{
		if (!s_Vehicle)
			return;
		VehicleWheeledSimulation simulation = VehicleWheeledSimulation.Cast(s_Vehicle.FindComponent(VehicleWheeledSimulation));
		if (!simulation || !simulation.IsValid())
			return;
		if (!simulation.EngineIsOn())
			simulation.EngineStart();
		float rpm = simulation.EngineGetRPM();
		s_fShift -= 0.016;
		if (s_bAuto && s_fShift <= 0)
		{
			if (rpm > 2250 && s_iGear < 7)
			{
				s_iGear++;
				s_fShift = 1;
			}
			else if (rpm < 1100 && s_iGear > 2)
			{
				s_iGear--;
				s_fShift = 1;
			}
		}
		simulation.SetGear(s_iGear);
		simulation.SetClutch(Math.Clamp((rpm - 900) / 500, 0, 1));
		simulation.SetThrottle(s_fThrottle);
		simulation.SetSteering(s_fSteering);
		simulation.SetBreak(s_fBrake, false);
	}

	//! "name value [name value ...]": sets animation signals of the vehicle
	protected string Signal(string arg)
	{
		array<string> words = {};
		arg.Split(" ", words, true);
		if (!s_Vehicle)
			return "no vehicle";
		SignalsManagerComponent signals = SignalsManagerComponent.Cast(s_Vehicle.FindComponent(SignalsManagerComponent));
		if (!signals)
			return "no signals";
		string text;
		if (words.Count() == 1)
			return words[0] + " " + signals.GetSignalValue(signals.FindSignal(words[0]));
		for (int i = 0; i + 1 < words.Count(); i += 2)
		{
			// the doors follow the game's own door state every frame: leave them to this signal
			Andx_FennekDoorComponent doors = Andx_FennekDoorComponent.Cast(s_Vehicle.FindComponent(Andx_FennekDoorComponent));
			if (doors && words[i].Contains("_Door_"))
				doors.ClearEventMask(s_Vehicle, EntityEvent.FRAME);
			int index = signals.FindSignal(words[i]);
			if (index >= 0)
				signals.SetSignalValue(index, words[i + 1].ToFloat());
			else if (!SetTurretSignal(words[i], words[i + 1].ToFloat()))
				text += "unknown signal " + words[i] + "\n";
		}
		return text + "ok";
	}

	protected static ref array<float> s_aMast;

	//! "start" records the height of the sensor in every frame, without text: the record as "signal height" per frame
	protected string Mast(string arg)
	{
		GetGame().GetCallqueue().Remove(MastStep);
		if (arg == "start")
		{
			s_aMast = {};
			GetGame().GetCallqueue().CallLater(MastStep, 0, true);
			return "ok";
		}

		string text;
		for (int i = 0; s_aMast && i + 2 < s_aMast.Count(); i += 3)
			text += string.Format("%1 %2 %3\n", s_aMast[i], s_aMast[i + 1], s_aMast[i + 2]);
		return text;
	}

	protected static void MastStep()
	{
		if (!s_Vehicle)
			return;

		Andx_FennekSensorComponent sensor = Andx_FennekSensorComponent.Cast(s_Vehicle.FindComponent(Andx_FennekSensorComponent));
		SignalsManagerComponent signals = SignalsManagerComponent.Cast(s_Vehicle.FindComponent(SignalsManagerComponent));
		if (!sensor || !sensor.GetMastSensor() || !signals)
			return;

		s_aMast.Insert(GetGame().GetWorld().GetWorldTime() / 1000);
		s_aMast.Insert(signals.GetSignalValue(signals.FindSignal("Fennek_Mast_Lift")));
		s_aMast.Insert(s_Vehicle.CoordToLocal(sensor.GetMastSensor().GetOrigin())[1]);
	}

	//! The gunner's lid belongs to the weapon station
	protected bool SetTurretSignal(string name, float value)
	{
		TurretControllerComponent turret = FindTurret(s_Vehicle);
		if (!turret)
			return false;
		SignalsManagerComponent signals = SignalsManagerComponent.Cast(turret.GetOwner().FindComponent(SignalsManagerComponent));
		if (!signals || signals.FindSignal(name) < 0)
			return false;
		signals.SetSignalValue(signals.FindSignal(name), value);
		return true;
	}

	protected static IEntity s_User;
	protected static ref array<IEntity> s_aNear;

	protected IEntity SpawnSoldier(vector position)
	{
		EntitySpawnParams params = new EntitySpawnParams();
		params.TransformMode = ETransformMode.WORLD;
		params.Transform[3] = position;
		return GetGame().SpawnEntityPrefab(Resource.Load("{26A9756790131354}Prefabs/Characters/Factions/BLUFOR/US_Army/Character_US_Rifleman.et"), GetGame().GetWorld(), params);
	}

	//! Default crew in every seat, like "fill" in the Game Master
	protected string Fill()
	{
		if (!s_Vehicle)
			return "no vehicle";

		SCR_BaseCompartmentManagerComponent manager = SCR_BaseCompartmentManagerComponent.Cast(s_Vehicle.FindComponent(SCR_BaseCompartmentManagerComponent));
		array<ECompartmentType> types = {ECompartmentType.PILOT, ECompartmentType.TURRET, ECompartmentType.CARGO};
		return manager.SpawnDefaultOccupants(types).ToString();
	}

	//! "seat [door]": lists the seats without a number; puts a new soldier into a seat, through a door if one is given
	protected string Crew(string arg)
	{
		if (!s_Vehicle)
			return "no vehicle";
		BaseCompartmentManagerComponent manager = BaseCompartmentManagerComponent.Cast(s_Vehicle.FindComponent(BaseCompartmentManagerComponent));
		if (!manager)
			return "no seats";
		array<BaseCompartmentSlot> slots = {};
		manager.GetCompartments(slots);
		array<string> words = {};
		arg.Split(" ", words, true);
		if (words.IsEmpty())
		{
			string text;
			foreach (int i, BaseCompartmentSlot slot : slots)
			{
				text += i.ToString() + " " + slot.GetCompartmentName() + " type " + typename.EnumToString(ECompartmentType, slot.GetType()) + " occupant " + slot.GetOccupant();
				if (slot.GetOccupant())
					text += " at " + s_Vehicle.CoordToLocal(slot.GetOccupant().GetOrigin()).ToString();
				text += "\n";
			}
			return text;
		}
		int index = words[0].ToInt();
		if (index >= slots.Count())
			return "no such seat";
		int door = -1;
		if (words.Count() > 1)
			door = words[1].ToInt();
		s_User = SpawnSoldier(s_Vehicle.CoordToParent("-2.2 0 0.3"));
		CompartmentAccessComponent access = CompartmentAccessComponent.Cast(s_User.FindComponent(CompartmentAccessComponent));
		return access.GetInVehicle(s_Vehicle, slots[index], door < 0, door, ECloseDoorAfterActions.CLOSE_DOOR, true).ToString();
	}

	//! Terrain, or the height of the vehicle in test worlds whose floor is an object
	protected float GroundY(vector position)
	{
		float y = GetGame().GetWorld().GetSurfaceY(position[0], position[2]);
		if (s_Vehicle && y < s_Vehicle.GetOrigin()[1] - 100)
			return s_Vehicle.GetOrigin()[1];

		return y;
	}

	//! "x y z": a soldier on foot at this point of the vehicle
	protected string User(string arg)
	{
		if (!s_Vehicle)
			return "no vehicle";
		vector position = s_Vehicle.CoordToParent(arg.ToVector());
		position[1] = GroundY(position);
		// always a new one: a soldier whose vehicle was deleted under them keeps the pose of the seat
		if (s_User)
			SCR_EntityHelper.DeleteEntityAndChildren(s_User);
		s_User = SpawnSoldier(position);
		return position.ToString();
	}

	//! "in seat door", "out door", "turnout 0/1" for the soldier at the vehicle, with animations; without arguments: state
	protected string Seat(string arg)
	{
		if (!s_Vehicle || !s_User)
			return "no vehicle or no soldier";
		array<string> words = {};
		arg.Split(" ", words, true);
		CompartmentAccessComponent access = CompartmentAccessComponent.Cast(s_User.FindComponent(CompartmentAccessComponent));
		BaseCompartmentManagerComponent manager = BaseCompartmentManagerComponent.Cast(s_Vehicle.FindComponent(BaseCompartmentManagerComponent));
		string text;
		if (words.Count() > 2 && words[0] == "in")
		{
			array<BaseCompartmentSlot> slots = {};
			manager.GetCompartments(slots);
			int door = words[2].ToInt();
			text = "access " + access.CanAccessDoor(s_Vehicle, manager, door) + " via door " + access.CanGetInVehicleViaDoor(s_Vehicle, manager, door) + " done " + access.GetInVehicle(s_Vehicle, slots[words[1].ToInt()], false, door, ECloseDoorAfterActions.CLOSE_DOOR, false) + " ";
		}
		if (words.Count() > 1 && words[0] == "out")
			text = "can " + access.CanGetOutVehicle() + " via door " + access.CanGetOutVehicleViaDoor(words[1].ToInt()) + " done " + access.GetOutVehicle(EGetOutType.ANIMATED, words[1].ToInt(), ECloseDoorAfterActions.CLOSE_DOOR, false) + " ";
		if (words.Count() > 1 && words[0] == "turnout")
			text = "done " + access.TurnOut(words[1] == "1") + " ";
		text += "inside " + access.IsInCompartment() + " getting in " + access.IsGettingIn() + " out " + access.IsGettingOut();
		BaseCompartmentSlot slot = access.GetCompartment();
		if (slot)
			text += " " + slot.GetCompartmentName() + " can turn out " + slot.CanTurnOut() + " turned out " + slot.IsOccupantTurnedOut();
		return text + " at " + s_Vehicle.CoordToLocal(s_User.GetOrigin());
	}

	//! Every action point of the vehicle with its actions, asked as if the soldier looked at that point
	protected string Look()
	{
		if (!s_Vehicle || !s_User)
			return "no vehicle or no soldier";
		s_aNear = {};
		GetGame().GetWorld().QueryEntitiesBySphere(s_Vehicle.GetOrigin(), 60, AddNear);
		string text;
		foreach (IEntity entity : s_aNear)
		{
			array<UserActionContext> contexts = {};
			ActionsManagerComponent.Cast(entity.FindComponent(ActionsManagerComponent)).GetContextList(contexts);
			foreach (UserActionContext context : contexts)
			{
				array<BaseUserAction> actions = {};
				context.GetActionsList(actions);
				text += context.GetContextName() + " " + s_Vehicle.CoordToLocal(context.GetOrigin()) + " radius " + context.GetRadius() + "\n";
				foreach (BaseUserAction action : actions)
				{
					action.SetActiveContext(context);
					// the game looks the door up only for the player's own soldier
					SCR_CompartmentUserAction seat = SCR_CompartmentUserAction.Cast(action);
					if (seat && seat.GetCompartmentSlot())
						seat.SetCompartmentDoorInfoIndex(seat.GetCompartmentSlot().PickDoorIndexForPoint(context.GetOrigin()));
					bool allowed = action.CanBePerformed(s_User);
					text += "   " + action.Type() + " '" + action.GetActionName() + "' shown " + action.CanBeShown(s_User) + " allowed " + allowed;
					if (!allowed)
						text += " because " + action.GetCannotPerformReason();
					if (seat)
					{
						text += " door " + seat.GetCompartmentDoorInfoIndex();
						seat.SetCompartmentDoorInfoIndex(-1);
					}
					text += "\n";
				}
			}
		}
		return text;
	}

	//! "0/1": all lights off or on; names: these on
	protected string Lights(string arg)
	{
		BaseLightManagerComponent lights = BaseLightManagerComponent.Cast(s_Vehicle.FindComponent(BaseLightManagerComponent));
		if (!lights)
			return "no lights";
		string text;
		for (int i = 0; i < 32; i++)
		{
			string kind = typename.EnumToString(ELightType, i);
			if (kind.IsEmpty() || kind.Contains("unknown"))
				continue;
			if (arg == "0" || arg == "1")
				lights.SetLightsState(i, arg == "1");
			else if (arg.Contains(kind))
				lights.SetLightsState(i, true);
			text += kind + "=" + lights.GetLightsState(i) + " ";
		}
		array<BaseLightSlot> slots = {};
		lights.GetLights(slots);
		return text + " lights " + slots.Count();
	}

	//! "zone share" sets a hit zone, "all 0" destroys; without arguments: list
	protected string Health(string arg)
	{
		SCR_DamageManagerComponent damage = SCR_DamageManagerComponent.Cast(s_Vehicle.FindComponent(SCR_DamageManagerComponent));
		if (!damage)
			return "no damage manager";
		array<string> words = {};
		arg.Split(" ", words, true);
		array<HitZone> zones = {};
		damage.GetAllHitZones(zones);
		string text = typename.EnumToString(EDamageState, damage.GetState()) + "\n";
		foreach (HitZone zone : zones)
		{
			if (words.Count() > 1 && (zone.GetName() == words[0]))
				zone.SetHealthScaled(words[1].ToFloat());
			text += zone.GetName() + " " + zone.GetHealthScaled() + " of " + zone.GetMaxHealth() + "\n";
		}
		if (words.Count() > 0 && words[0] == "all")
			damage.SetHealthScaled(words[1].ToFloat());
		return text;
	}

	protected static ref map<string, float> s_mPressed = new map<string, float>();

	//! "Action value": holds an input action for the player until it is set to 0; without arguments: releases all
	protected string Press(string arg)
	{
		array<string> words = {};
		arg.Split(" ", words, true);
		GetGame().GetCallqueue().Remove(PressStep);
		if (words.IsEmpty())
			s_mPressed.Clear();
		else if (words.Count() > 1 && words[1] != "0")
			s_mPressed.Set(words[0], words[1].ToFloat());
		else
			s_mPressed.Remove(words[0]);
		if (!s_mPressed.IsEmpty())
			GetGame().GetCallqueue().CallLater(PressStep, 0, true);
		return s_mPressed.Count().ToString() + " held";
	}

	protected static void PressStep()
	{
		foreach (string action, float value : s_mPressed)
			GetGame().GetInputManager().SetActionValue(action, value);
	}

	//! The player takes over the test soldier and sees through their eyes; the free camera ends
	protected string Me()
	{
		PlayerController player = GetGame().GetPlayerController();
		if (!player || !s_User)
			return "no player or soldier";
		s_aCamera = null;
		GetGame().GetCallqueue().Remove(CameraStep);
		player.SetControlledEntity(s_User);
		return player.GetControlledEntity().ToString() + " camera " + GetGame().GetCameraManager().CurrentCamera();
	}

	protected TurretControllerComponent FindTurret(IEntity parent)
	{
		if (!parent)
			return null;
		IEntity child = parent.GetChildren();
		while (child)
		{
			TurretControllerComponent turret = TurretControllerComponent.Cast(child.FindComponent(TurretControllerComponent));
			if (!turret)
				turret = FindTurret(child);
			if (turret)
				return turret;
			child = child.GetSibling();
		}
		return null;
	}

	//! A widget and everything below it: opacity, visible or not, position and size
	protected string Widgets(Widget widget, string indent)
	{
		if (!widget)
			return "no such widget";
		float x, y, w, h;
		widget.GetScreenPos(x, y);
		widget.GetScreenSize(w, h);
		string text = indent + widget.GetName() + " opacity " + widget.GetOpacity() + " visible " + widget.IsVisible() + " at " + x + " " + y + " size " + w + " " + h + "\n";
		Widget child = widget.GetChildren();
		while (child)
		{
			text += Widgets(child, indent + " ");
			child = child.GetSibling();
		}
		return text;
	}

	//! "aim yaw pitch | select N | fire 0/1 | ads 0/1 | sight N | next | zoom N | range metres | laser | reload", or nothing: weapon station with its weapons and ammunition
	protected string Gun(string arg)
	{
		TurretControllerComponent turret;
		if (s_User)
		{
			CompartmentAccessComponent access = CompartmentAccessComponent.Cast(s_User.FindComponent(CompartmentAccessComponent));
			if (access && access.GetCompartment())
			{
				turret = TurretControllerComponent.Cast(access.GetCompartment().GetController());
				if (!turret)
					turret = access.GetCompartment().GetAttachedTurret();
			}
		}
		if (!turret)
			turret = FindTurret(s_Vehicle);
		if (!turret)
			return "no weapon station";
		array<string> words = {};
		arg.Split(" ", words, true);
		array<WeaponSlotComponent> slots = {};
		BaseWeaponManagerComponent weapons = turret.GetWeaponManager();
		weapons.GetWeaponsSlots(slots);
		string done;
		if (words.Count() > 2 && words[0] == "aim")
			turret.SetAimingAngles(words[1].ToFloat() * Math.DEG2RAD, words[2].ToFloat() * Math.DEG2RAD);
		if (words.Count() > 1 && words[0] == "select")
			done = turret.SelectWeapon(s_User, slots[words[1].ToInt()]).ToString();
		if (words.Count() > 1 && words[0] == "fire")
			turret.SetFireWeaponWanted(words[1] == "1");
		if (words.Count() > 1 && words[0] == "ads")
			turret.SetWeaponADS(words[1] == "1");
		if (words.Count() > 1 && words[0] == "sight")
			turret.GetTurretComponent().SetSights(words[1].ToInt());
		if (words.Count() > 0 && words[0] == "next" && s_User)
			SCR_CharacterControllerComponent.Cast(s_User.FindComponent(SCR_CharacterControllerComponent)).SetNextSights(); // as the key does
		if (words.Count() > 0 && words[0] == "reload")
		{
			Andx_FennekLoaderComponent loader = Andx_FennekLoaderComponent.Cast(turret.GetOwner().FindComponent(Andx_FennekLoaderComponent));
			if (loader)
				loader.Load();
		}
		SCR_2DSightsComponent sights = SCR_2DSightsComponent.Cast(turret.GetTurretComponent().GetSights());
		if (words.Count() > 1 && words[0] == "zoom" && Andx_FennekSightComponent.Cast(sights))
		{
			// steps up or down, as the mouse wheel does
			int steps = words[1].ToInt();
			for (int z = 0; z < Math.AbsInt(steps); z++)
				Andx_FennekSightComponent.Cast(sights).StepZoom(Math.Clamp(steps, -1, 1));
		}
		Andx_FennekSightComponent own = Andx_FennekSightComponent.Cast(sights);
		if (words.Count() > 1 && words[0] == "range" && own)
			own.SetRange(words[1].ToFloat());
		if (words.Count() > 0 && words[0] == "laser" && own)
			own.Measure();
		if (own)
		{
			vector mount[4];
			own.GetPositionPointInfo().GetLocalTransform(mount);
			done += " fov " + own.GetFOV() + " base " + own.GetFovZoomed() + " range " + own.GetRange() + " lens " + mount[3] + " " + mount[2];
			vector view[4];
			GetGame().GetWorld().GetCurrentCamera(view);
			done += " camera " + view[3] + " looks " + view[2] + " up " + view[1] + " from vehicle " + s_Vehicle.CoordToLocal(view[3]) + " " + s_Vehicle.VectorToLocal(view[2]);
			Andx_FennekSensorComponent sensor = Andx_FennekSensorComponent.Cast(turret.GetOwner().GetRootParent().FindComponent(Andx_FennekSensorComponent));
			if (sensor && sensor.GetTripodSensor())
			{
				sensor.GetTripodSensor().GetWorldTransform(view);
				done += " tripod " + view[3] + " looks " + view[2] + " up " + view[1];
				array<IEntity> parts = {turret.GetOwner(), sensor.GetTripodSensor()};
				foreach (IEntity part : parts)
				{
					SignalsManagerComponent signals = SignalsManagerComponent.Cast(part.FindComponent(SignalsManagerComponent));
					if (!signals)
						continue;
					array<string> names = {"AimTurnTurret", "AimElevationTurret", "AimTurn", "AimElevation"};
					done += " [";
					foreach (string signalName : names)
						done += signalName + "=" + signals.GetSignalValue(signals.FindSignal(signalName)) + " ";
					done += "]";
				}
			}
		}
		string text = done + " aim " + turret.GetTurretComponent().GetAimingRotation() + " wanted " + turret.GetTurretComponent().GetAimingRotationWanted() + " sight " + turret.IsWeaponADS() + " reloading " + typename.EnumToString(ETurretReloadState, turret.GetReloadingState()) + "\n";
		vector mat[4];
		if (weapons.GetCurrentMuzzleTransform(mat))
			text += "muzzle " + s_Vehicle.CoordToLocal(mat[3]) + " direction " + s_Vehicle.VectorToLocal(mat[2]) + "\n";
		foreach (int i, WeaponSlotComponent slot : slots)
		{
			text += i.ToString() + " " + slot.GetWeaponEntity();
			if (slot.GetCurrentMuzzle())
				text += " rounds " + slot.GetCurrentMuzzle().GetAmmoCount() + "/" + slot.GetCurrentMuzzle().GetMaxAmmoCount();
			if (slot == weapons.GetCurrentSlot())
				text += " (selected)";
			Andx_FennekGunComponent parts;
			if (slot.GetWeaponEntity())
				parts = Andx_FennekGunComponent.Cast(slot.GetWeaponEntity().FindComponent(Andx_FennekGunComponent));
			if (parts)
				text += " " + parts.Describe();
			text += "\n";
		}
		return text;
	}

	//! "mask": connects the soldier's seat to its turret again with these input contexts (1 general, 2 aiming, 4 optics, 8 weapon, 16 weapon aiming);
	//! without arguments: which input contexts are active
	protected string Connect(string arg)
	{
		string text;
		CompartmentAccessComponent access = CompartmentAccessComponent.Cast(s_User.FindComponent(CompartmentAccessComponent));
		BaseCompartmentSlot seat = access.GetCompartment();
		if (seat && seat.GetAttachedTurret())
		{
			TurretControllerComponent turret = seat.GetAttachedTurret();
			if (arg != "")
			{
				seat.DetachTurret();
				seat.AttachTurret(turret, arg.ToInt());
			}
			text = "mask " + turret.GetContextIDs() + " optics " + ETurretContextID.TURRET_OPSCONTEXT + " ";
		}
		array<string> names = {"TurretContext", "TurretMovementContext", "TurretOpticsContext", "TurretWeaponContext", "TurretWeaponAimContext", "TurretWeaponMagnificationContext", "VehicleContext", "CharacterMovementContext", "CharacterFreelookMouseContext", "CharacterFreelookGamepadContext", "PlayerCameraContext", "ActionMenuContext"};
		foreach (string name : names)
			text += name + "=" + GetGame().GetInputManager().IsContextActive(name) + " ";
		CharacterControllerComponent controller = CharacterControllerComponent.Cast(s_User.FindComponent(CharacterControllerComponent));
		text += "free look " + controller.IsFreeLookEnabled() + " input " + controller.GetFreeLookInput() + " forced " + (seat && seat.GetForceFreeLook());
		return text;
	}

	//! State of free look. "0/1": forced off or on; "-1 0/1 0/1 0/1": input, mouse and controller, leaves forced alone
	protected string FreeLook(string arg)
	{
		array<string> words = {};
		arg.Split(" ", words, true);
		CharacterControllerComponent controller = CharacterControllerComponent.Cast(s_User.FindComponent(CharacterControllerComponent));
		if (words.Count() > 0 && words[0] != "-1")
			controller.SetForcedFreeLook(words[0] == "1");
		if (words.Count() > 3)
			controller.SetFreeLook(words[1] == "1", words[2] == "1", words[3] == "1");
		return "forced " + controller.IsFreeLookForced() + " enforced " + controller.IsFreeLookEnforced() + " enabled " + controller.IsFreeLookEnabled() + " input " + controller.GetFreeLookInput() + " mouse " + controller.GetFreeLookMouse() + " controller " + controller.GetFreeLookController();
	}

	protected static ref array<string> s_aWatched = {};
	protected static string s_sWatchLast;

	//! "1": records camera, head and state of the soldier every frame, only when something changes; without arguments: stops and returns the record
	protected string Watch(string arg)
	{
		GetGame().GetCallqueue().Remove(WatchStep);
		if (arg != "")
		{
			s_aWatched.Clear();
			s_sWatchLast = "";
			GetGame().GetCallqueue().CallLater(WatchStep, 0, true);
			return "recording";
		}
		string text;
		foreach (string line : s_aWatched)
			text += line + "\n";
		return text;
	}

	protected static string Short(vector v)
	{
		return v[0].ToString(-1, 2) + " " + v[1].ToString(-1, 2) + " " + v[2].ToString(-1, 2);
	}

	protected static void WatchStep()
	{
		if (!s_User || !s_Vehicle || s_aWatched.Count() > 400)
			return;
		vector camera[4], head[4];
		GetGame().GetWorld().GetCurrentCamera(camera);
		Animation animation = s_User.GetAnimation();
		animation.GetBoneMatrix(animation.GetBoneIndex("Head"), head);
		CompartmentAccessComponent access = CompartmentAccessComponent.Cast(s_User.FindComponent(CompartmentAccessComponent));
		BaseCompartmentSlot seat = access.GetCompartment();
		string state = "camera " + Short(s_Vehicle.CoordToLocal(camera[3])) + " head " + Short(s_Vehicle.CoordToLocal(s_User.CoordToParent(head[3])));
		if (seat)
		{
			state += " out " + seat.IsOccupantTurnedOut() + " hatch " + seat.GetManager().IsDoorOpen(seat.GetTurnOutDoorIndex());
			TurretControllerComponent turret = TurretControllerComponent.Cast(seat.GetController());
			if (!turret)
				turret = seat.GetAttachedTurret();
			if (turret)
				state += " sight " + turret.IsWeaponADS();
		}
		if (state == s_sWatchLast)
			return;
		s_sWatchLast = state;
		s_aWatched.Insert(System.GetTickCount().ToString() + " " + state);
	}

	protected static IEntity s_Other;

	//! "prefab x z": a second vehicle at this point of the first one; without arguments: where both are
	protected string Other(string arg)
	{
		if (!s_Vehicle)
			return "no vehicle";
		array<string> words = {};
		arg.Split(" ", words, true);
		if (words.Count() > 2)
		{
			EntitySpawnParams params = new EntitySpawnParams();
			params.TransformMode = ETransformMode.WORLD;
			vector position = s_Vehicle.CoordToParent(Vector(words[1].ToFloat(), 0, words[2].ToFloat()));
			position[1] = GetGame().GetWorld().GetSurfaceY(position[0], position[2]) + 0.1;
			params.Transform[3] = position;
			s_Other = GetGame().SpawnEntityPrefab(Resource.Load(words[0]), GetGame().GetWorld(), params);
		}
		if (!s_Other)
			return "no second vehicle";
		return "first " + s_Vehicle.GetOrigin().ToString() + " second " + s_Other.GetOrigin().ToString() + " distance " + vector.Distance(s_Vehicle.GetOrigin(), s_Other.GetOrigin()).ToString();
	}

	protected static ref array<IEntity> s_aConvoy = {};
	protected static vector s_vConvoy;

	//! "x z yaw km/h prefab [prefab ...]": vehicles one behind the other that glide along from this point of the first one; without arguments they are removed
	protected string Convoy(string arg)
	{
		GetGame().GetCallqueue().Remove(ConvoyStep);
		foreach (IEntity old : s_aConvoy)
		{
			if (old)
				SCR_EntityHelper.DeleteEntityAndChildren(old);
		}

		s_aConvoy.Clear();
		array<string> words = {};
		arg.Split(" ", words, true);
		if (!s_Vehicle || words.Count() < 5)
			return "removed";
		EntitySpawnParams params = new EntitySpawnParams();
		params.TransformMode = ETransformMode.WORLD;
		Math3D.AnglesToMatrix(Vector(words[2].ToFloat(), 0, 0), params.Transform);
		vector forward = params.Transform[2];
		s_vConvoy = forward * (words[3].ToFloat() / 3.6);
		vector start = s_Vehicle.GetOrigin() + Vector(words[0].ToFloat(), 0, words[1].ToFloat());
		for (int i = 4; i < words.Count(); i++)
		{
			vector position = start - forward * (15 * (i - 4));
			position[1] = GroundY(position) + 0.1;
			params.Transform[3] = position;
			s_aConvoy.Insert(GetGame().SpawnEntityPrefab(Resource.Load(words[i]), GetGame().GetWorld(), params));
		}
		GetGame().GetCallqueue().CallLater(ConvoyStep, 0, true);
		return s_aConvoy.Count().ToString() + " vehicles";
	}

	protected static void ConvoyStep()
	{
		foreach (IEntity vehicle : s_aConvoy)
		{
			if (vehicle && vehicle.GetPhysics())
				vehicle.GetPhysics().SetVelocity(s_vConvoy);
		}
	}

	//! Ground sensors near the vehicle and the reports it has received
	protected string Reports()
	{
		if (!s_Vehicle)
			return "no vehicle";
		Andx_FennekGroundSensorStoreComponent store = Andx_FennekGroundSensorStoreComponent.Cast(s_Vehicle.FindComponent(Andx_FennekGroundSensorStoreComponent));
		if (!store)
			return "no store";
		string text = "on board " + store.GetStationsOnBoard() + " of " + store.GetStationCount() + "\n" + store.GetReportText();
		foreach (IEntity vehicle : s_aConvoy)
		{
			if (vehicle)
				text += "\nconvoy at " + s_Vehicle.CoordToLocal(vehicle.GetOrigin()).ToString();
		}
		return text;
	}

	//! "x y z x y z", from and to in the axes of the vehicle: first collider in the way of a bullet, with material and place
	protected string Trace(string arg)
	{
		array<string> words = {};
		arg.Split(" ", words, true);
		if (!s_Vehicle || words.Count() < 6)
			return "no vehicle or too few values";

		TraceParam trace = new TraceParam();
		trace.Start = s_Vehicle.CoordToParent(Vector(words[0].ToFloat(), words[1].ToFloat(), words[2].ToFloat()));
		trace.End = s_Vehicle.CoordToParent(Vector(words[3].ToFloat(), words[4].ToFloat(), words[5].ToFloat()));
		trace.Flags = TraceFlags.ENTS;
		trace.LayerMask = EPhysicsLayerPresets.Projectile;
		float share = s_Vehicle.GetWorld().TraceMove(trace, null);
		if (share >= 1)
			return "nothing";

		string material;
		GameMaterial surface = trace.SurfaceProps;
		if (surface)
			material = surface.GetName();
		return trace.ColliderName + " " + material + " at " + s_Vehicle.CoordToLocal(vector.Lerp(trace.Start, trace.End, share));
	}

	//! "prefab x y z x y z": fires a bullet from the first to the second point, in the axes of the vehicle
	protected string Shoot(string arg)
	{
		array<string> words = {};
		arg.Split(" ", words, true);
		if (!s_Vehicle || words.Count() < 7)
			return "no vehicle or too few values";

		vector from = s_Vehicle.CoordToParent(Vector(words[1].ToFloat(), words[2].ToFloat(), words[3].ToFloat()));
		vector to = s_Vehicle.CoordToParent(Vector(words[4].ToFloat(), words[5].ToFloat(), words[6].ToFloat()));
		EntitySpawnParams params = new EntitySpawnParams();
		params.TransformMode = ETransformMode.WORLD;
		Math3D.MatrixFromForwardVec(vector.Direction(from, to).Normalized(), params.Transform);
		params.Transform[3] = from;
		IEntity bullet = GetGame().SpawnEntityPrefab(Resource.Load(words[0]), s_Vehicle.GetWorld(), params);
		if (!bullet)
			return "no such bullet";

		ProjectileMoveComponent move = ProjectileMoveComponent.Cast(bullet.FindComponent(ProjectileMoveComponent));
		move.Launch(params.Transform[2], vector.Zero, 1, bullet, null, null, null, null);
		return "ok";
	}

	//! Litres in every tank, and the health of everybody on board
	protected string Fuel()
	{
		string text;
		FuelManagerComponent manager = FuelManagerComponent.Cast(s_Vehicle.FindComponent(FuelManagerComponent));
		array<BaseFuelNode> nodes = {};
		manager.GetFuelNodesList(nodes);
		foreach (BaseFuelNode node : nodes)
			text += "tank " + node.GetFuel() + " of " + node.GetMaxFuel() + "\n";

		array<BaseCompartmentSlot> slots = {};
		BaseCompartmentManagerComponent.Cast(s_Vehicle.FindComponent(BaseCompartmentManagerComponent)).GetCompartments(slots);
		foreach (int i, BaseCompartmentSlot slot : slots)
		{
			if (!slot.GetOccupant())
				continue;

			SCR_DamageManagerComponent damage = SCR_DamageManagerComponent.Cast(slot.GetOccupant().FindComponent(SCR_DamageManagerComponent));
			text += "seat " + i + " health " + damage.GetHealthScaled() + " " + typename.EnumToString(EDamageState, damage.GetState()) + "\n";
		}
		return text;
	}

	//! "name part": positions of matching bones of every occupant and of the vehicle, in vehicle space. "+name part": the three axes as well
	protected string Bones(string part)
	{
		if (!s_Vehicle)
			return "no vehicle";
		array<IEntity> entities = {s_Vehicle};
		array<BaseCompartmentSlot> slots = {};
		BaseCompartmentManagerComponent.Cast(s_Vehicle.FindComponent(BaseCompartmentManagerComponent)).GetCompartments(slots);
		foreach (BaseCompartmentSlot slot : slots)
		{
			if (slot.GetOccupant())
				entities.Insert(slot.GetOccupant());
		}
		bool axes = part.StartsWith("+");
		if (axes)
			part = part.Substring(1, part.Length() - 1);

		string text;
		foreach (int i, IEntity entity : entities)
		{
			array<string> names = {};
			entity.GetAnimation().GetBoneNames(names);
			foreach (string name : names)
			{
				if (!name.Contains(part))
					continue;
				vector mat[4];
				entity.GetAnimation().GetBoneMatrix(entity.GetAnimation().GetBoneIndex(name), mat);
				text += i.ToString() + " " + name + " " + s_Vehicle.CoordToLocal(entity.CoordToParent(mat[3])).ToString();
				for (int axis = 0; axes && axis < 3; axis++)
					text += " " + s_Vehicle.VectorToLocal(entity.VectorToParent(mat[axis])).ToString();
				text += "\n";
			}
		}
		return text;
	}

	protected bool AddNear(IEntity entity)
	{
		if (entity.GetPrefabData() && entity.GetPrefabData().GetPrefabName().Contains("Fennek") && entity.FindComponent(ActionsManagerComponent))
			s_aNear.Insert(entity);
		return true;
	}

	//! Lists the menu actions of the vehicle and its loose parts for the soldier, or performs one of them
	protected string Actions(int perform)
	{
		if (!s_Vehicle || !s_User)
			return "no vehicle or no soldier";
		s_aNear = {};
		GetGame().GetWorld().QueryEntitiesBySphere(s_Vehicle.GetOrigin(), 60, AddNear);
		string text;
		int number;
		foreach (IEntity entity : s_aNear)
		{
			array<BaseUserAction> actions = {};
			ActionsManagerComponent.Cast(entity.FindComponent(ActionsManagerComponent)).GetActionsList(actions);
			foreach (BaseUserAction action : actions)
			{
				if (perform < 0)
					text += number.ToString() + " " + action.Type().ToString() + " '" + action.GetActionName() + "' shown " + action.CanBeShown(s_User).ToString() + " allowed " + action.CanBePerformed(s_User).ToString() + "\n";
				else if (perform == number)
				{
					ScriptedUserAction scripted = ScriptedUserAction.Cast(action);
					if (!scripted)
						return "cannot be started by a script: " + action.Type().ToString();
					scripted.PerformAction(entity, s_User);
					return "performed " + action.Type().ToString();
				}
				number++;
			}
		}
		return text;
	}

	//! What the player is aiming at, and for every action point with this name: angle right, angle up, distance
	protected string Aim(string name)
	{
		SCR_InteractionHandlerComponent handler = SCR_InteractionHandlerComponent.Cast(GetGame().GetPlayerController().FindComponent(SCR_InteractionHandlerComponent));
		UserActionContext current = handler.GetCurrentContext();
		string text = "current";
		if (current)
		{
			text += " " + current.GetContextName() + ":";
			array<BaseUserAction> actions = {};
			current.GetActionsList(actions);
			foreach (BaseUserAction action : actions)
			{
				action.SetActiveContext(current);
				if (action.CanBeShown(s_User))
					text += " [" + action.GetActionName() + " " + action.CanBePerformed(s_User) + "]";
			}
		}
		vector camera[4];
		GetGame().GetCameraManager().CurrentCamera().GetWorldCameraTransform(camera);
		array<UserActionContext> contexts = {};
		ActionsManagerComponent.Cast(s_Vehicle.FindComponent(ActionsManagerComponent)).GetContextList(contexts);
		foreach (UserActionContext context : contexts)
		{
			if (context.GetContextName() != name)
				continue;
			vector to = (context.GetOrigin() - camera[3]).InvMultiply3(camera);
			text += " | " + Math.Atan2(to[0], to[2]) * Math.RAD2DEG + " " + Math.Atan2(to[1], to[2]) * Math.RAD2DEG + " " + to.Length();
		}
		return text;
	}

	//! State of the mirrors, pictures per second and the player's eye in vehicle space
	protected string Mirrors()
	{
		if (!s_Vehicle)
			return "no vehicle";
		Andx_FennekMirrorsComponent mirrors = Andx_FennekMirrorsComponent.Cast(s_Vehicle.FindComponent(Andx_FennekMirrorsComponent));
		if (!mirrors)
			return "no mirrors";
		vector camera[4];
		GetGame().GetWorld().GetCurrentCamera(camera);
		return mirrors.CountOn().ToString() + " on, fps " + System.GetFPS() + " eye " + s_Vehicle.CoordToLocal(camera[3]) + " looks " + s_Vehicle.VectorToLocal(camera[2]);
	}

	protected static ref array<float> s_aCamera;
	protected static UUID s_SavedId;
	protected static ref PersistenceResultCallback s_Loaded;

	protected static void OnLoaded(EPersistenceStatusCode code, Managed result, bool isLast, Managed context)
	{
		if (IEntity.Cast(result))
			s_Vehicle = IEntity.Cast(result);
	}

	//! "x y z  tx ty tz [fov]": holds the camera at a point of the vehicle, looking at another one
	protected string Camera(string arg)
	{
		array<string> words = {};
		arg.Split(" ", words, true);
		if (words.Count() < 6)
			return "too few values";
		bool running = s_aCamera != null;
		s_aCamera = {};
		foreach (string word : words)
			s_aCamera.Insert(word.ToFloat());
		if (!running)
			GetGame().GetCallqueue().CallLater(CameraStep, 0, true);
		return "ok";
	}

	protected static void CameraStep()
	{
		if (!s_Vehicle || !s_aCamera)
			return;
		BaseWorld world = s_Vehicle.GetWorld();
		vector from = s_Vehicle.CoordToParent(Vector(s_aCamera[0], s_aCamera[1], s_aCamera[2]));
		vector to = s_Vehicle.CoordToParent(Vector(s_aCamera[3], s_aCamera[4], s_aCamera[5]));
		vector mat[4];
		Math3D.DirectionAndUpMatrix(vector.Direction(from, to).Normalized(), vector.Up, mat);
		mat[3] = from;
		// the Game Master's camera moves itself and would undo the change below
		SCR_ManualCamera manual = SCR_ManualCamera.Cast(GetGame().GetCameraManager().CurrentCamera());
		if (manual)
		{
			manual.SetWorldTransform(mat);
			if (s_aCamera.Count() > 6)
				manual.SetVerticalFOV(s_aCamera[6]);
			return;
		}

		int camera = world.GetCurrentCameraId();
		world.SetCameraEx(camera, mat);
		world.SetCameraNearPlane(camera, 0.02);
		if (s_aCamera.Count() > 6)
			world.SetCameraVerticalFOV(camera, s_aCamera[6]);
	}

	protected string Report()
	{
		if (!s_Vehicle)
			return "no vehicle";
		vector mins, maxs;
		s_Vehicle.GetBounds(mins, maxs);
		string text = "class " + s_Vehicle.Type().ToString() + "\norigin " + s_Vehicle.GetOrigin().ToString() + " angles " + s_Vehicle.GetYawPitchRoll().ToString() + "\nbounds " + mins.ToString() + " " + maxs.ToString();
		Physics physics = s_Vehicle.GetPhysics();
		if (physics)
			text += "\nmass " + physics.GetMass().ToString() + " centre " + physics.GetCenterOfMass().ToString() + " speed " + physics.GetVelocity().ToString();
		else
			text += "\nno physics";
		VehicleWheeledSimulation simulation = VehicleWheeledSimulation.Cast(s_Vehicle.FindComponent(VehicleWheeledSimulation));
		if (simulation)
		{
			text += "\nsimulation valid " + simulation.IsValid().ToString() + " wheels " + simulation.WheelCount().ToString() + " rpm " + simulation.EngineGetRPM().ToString() + " gear " + simulation.GetGear().ToString() + " km/h " + simulation.GetSpeedKmh().ToString();
			for (int i = 0; i < simulation.WheelCount(); i++)
				text += "\nwheel " + i.ToString() + " contact " + simulation.WheelHasContact(i).ToString() + " mass " + simulation.WheelGetMass(i).ToString();
		}
		else
			text += "\nno simulation";
		IEntity child = s_Vehicle.GetChildren();
		while (child)
		{
			string name;
			if (child.GetPrefabData())
				name = child.GetPrefabData().GetPrefabName();
			text += "\nchild " + name + " " + s_Vehicle.CoordToLocal(child.GetOrigin()).ToString();
			child = child.GetSibling();
		}
		return text;
	}
}
